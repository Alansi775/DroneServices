import cv2
import threading
import time
from flask import Flask, Response

app = Flask(__name__)

# --- AYARLAR ---
FRAME_WIDTH = 640   # Hız için ideal
FRAME_HEIGHT = 360
JPEG_QUALITY = 40

# Global değişkenler
output_frame = None
lock = threading.Lock()

def gstreamer_pipeline():
    """IMX477 için donanım hızlandırmalı GStreamer hattı"""
    return (
        "nvarguscamerasrc sensor-mode=2 ! "
        "video/x-raw(memory:NVMM), width=1920, height=1080, format=(string)NV12, framerate=60/1 ! "
        "nvvidconv flip-method=0 ! "
        "video/x-raw, width=(int)%d, height=(int)%d, format=(string)BGRx ! "
        "videoconvert ! "
        "video/x-raw, format=(string)BGR ! appsink drop=1"
        % (FRAME_WIDTH, FRAME_HEIGHT)
    )

def camera_thread():
    global output_frame
    print("IMX477 Kamera başlatılıyor...")
    cap = cv2.VideoCapture(gstreamer_pipeline(), cv2.CAP_GSTREAMER)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    
    if not cap.isOpened():
        print("Kamera hatası! 'sudo systemctl restart nvargus-daemon' dene.")
        return
    
    while True:
        success, frame = cap.read()
        if success:
            with lock:
                output_frame = frame.copy()
        else:
            print("Frame okunamadı!")
            time.sleep(0.1)

def generate():
    global output_frame
    while True:
        with lock:
            if output_frame is None:
                continue
            
            (flag, encodedImage) = cv2.imencode(
                ".jpg", 
                output_frame, 
                [int(cv2.IMWRITE_JPEG_QUALITY), JPEG_QUALITY]
            )
            
            if not flag:
                continue
            
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + 
                   bytearray(encodedImage) + b'\r\n')

@app.route('/video_feed')
def video_feed():
    return Response(generate(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    t = threading.Thread(target=camera_thread, daemon=True)
    t.start()
    print(f"🚀 IMX477 Jetson Yayını: http://192.168.100.2:5000/video_feed")
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)