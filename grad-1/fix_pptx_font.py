import os
import shutil
import zipfile
import tempfile

SRC = 'Future_Humanitarian_ME_2026_2030.pptx'
OUT = 'Future_Humanitarian_ME_2026_2030_fixed.pptx'
FONT_NAME = 'Tajawal'

def patch_xml_text(text):
    # Ensure cs and ea typeface entries exist wherever latin typeface is set
    latin_tag = f'<a:latin typeface="{FONT_NAME}"/>'
    insert = f'<a:latin typeface="{FONT_NAME}"/>' + f'<a:cs typeface="{FONT_NAME}"/>' + f'<a:ea typeface="{FONT_NAME}"/>'
    if latin_tag in text:
        text = text.replace(latin_tag, insert)
    # Also handle cases where latin appears as empty element with closing tag
    latin_tag2 = f'<a:latin typeface="{FONT_NAME}"></a:latin>'
    insert2 = f'<a:latin typeface="{FONT_NAME}"></a:latin>' + f'<a:cs typeface="{FONT_NAME}"/>' + f'<a:ea typeface="{FONT_NAME}"/>'
    if latin_tag2 in text:
        text = text.replace(latin_tag2, insert2)
    return text

def main():
    if not os.path.exists(SRC):
        print('Source PPTX not found:', SRC)
        return

    tmpd = tempfile.mkdtemp(prefix='pptx_fix_')
    try:
        with zipfile.ZipFile(SRC, 'r') as z:
            z.extractall(tmpd)

        # Target folders to patch
        folders = [
            os.path.join(tmpd, 'ppt', 'slides'),
            os.path.join(tmpd, 'ppt', 'slideMasters'),
            os.path.join(tmpd, 'ppt', 'slideLayouts'),
            os.path.join(tmpd, 'ppt')
        ]

        patched_files = 0
        for folder in folders:
            if not os.path.isdir(folder):
                continue
            for fname in os.listdir(folder):
                if not fname.endswith('.xml'):
                    continue
                path = os.path.join(folder, fname)
                with open(path, 'r', encoding='utf-8') as f:
                    data = f.read()
                new = patch_xml_text(data)
                if new != data:
                    with open(path, 'w', encoding='utf-8') as f:
                        f.write(new)
                    patched_files += 1

        # Repackage
        with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as zout:
            for root, dirs, files in os.walk(tmpd):
                for file in files:
                    full = os.path.join(root, file)
                    arcname = os.path.relpath(full, tmpd)
                    zout.write(full, arcname)

        print(f'Patched {patched_files} XML files. Output: {OUT}')
    finally:
        shutil.rmtree(tmpd)

if __name__ == '__main__':
    main()
