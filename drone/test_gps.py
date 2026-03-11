import asyncio
from mavsdk import System

async def test_gps():
    drone = System(mavsdk_server_address="localhost", port=50051)
    print("📡 Connecting...")
    await drone.connect()
    
    print("⏳ Waiting for drone...")
    async for state in drone.core.connection_state():
        if state.is_connected:
            print("✅ Connected!")
            break
    
    print("\n🛰️ Testing GPS methods...\n")
    
    # Method 1: Raw GPS
    print("1️⃣ Testing raw_gps()...")
    try:
        count = 0
        async for raw_gps in drone.telemetry.raw_gps():
            print(f"   ✅ Raw GPS:")
            print(f"      Timestamp: {raw_gps.timestamp_us}")
            print(f"      Lat: {raw_gps.latitude_deg}")
            print(f"      Lon: {raw_gps.longitude_deg}")
            print(f"      Alt: {raw_gps.absolute_altitude_m}m")
            print(f"      Satellites: {raw_gps.satellite_num_visible}")
            count += 1
            if count >= 3:
                break
    except Exception as e:
        print(f"   ❌ raw_gps() error: {e}")
    
    # Method 2: Position
    print("\n2️⃣ Testing position()...")
    try:
        count = 0
        async for position in drone.telemetry.position():
            print(f"   ✅ Position:")
            print(f"      Lat: {position.latitude_deg}")
            print(f"      Lon: {position.longitude_deg}")
            print(f"      Alt: {position.absolute_altitude_m}m")
            count += 1
            if count >= 3:
                break
    except Exception as e:
        print(f"   ❌ position() error: {e}")
    
    # Method 3: GPS Info
    print("\n3️⃣ Testing gps_info()...")
    try:
        count = 0
        async for gps_info in drone.telemetry.gps_info():
            print(f"   ✅ GPS Info:")
            print(f"      Satellites: {gps_info.num_satellites}")
            print(f"      Fix type: {gps_info.fix_type}")
            count += 1
            if count >= 3:
                break
    except Exception as e:
        print(f"   ❌ gps_info() error: {e}")
    
    print("\n✅ Test complete!")

if __name__ == "__main__":
    asyncio.run(test_gps())
