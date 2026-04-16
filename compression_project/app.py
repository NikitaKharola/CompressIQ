from flask import Flask, render_template, request, send_file
import os
from werkzeug.utils import secure_filename

from huffman import compress_to_file, huffman_decompress
from dct_utils import compress_image_dct

app = Flask(__name__)

UPLOAD_FOLDER = 'uploads'
COMPRESSED_FOLDER = 'compressed'

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(COMPRESSED_FOLDER, exist_ok=True)

# ---------------- VIDEO ----------------
def compress_video(input_path, output_path):
    command = f'ffmpeg -y -i "{input_path}" -vcodec libx265 -crf 28 "{output_path}"'
    result = os.system(command)

    if result != 0:
        raise Exception("FFmpeg failed")
    return True


# ---------------- HOME ----------------
@app.route('/')
def index():
    return render_template('index.html')


# ---------------- TEXT COMPRESSION ----------------
@app.route('/compress_text', methods=['POST'])
def compress_text():
    file = request.files.get('file')

    if not file or file.filename == '':
        return render_template('index.html', text_compressed="❌ No file selected")

    filename = secure_filename(file.filename)
    path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(path)

    with open(path, 'r', encoding='utf-8') as f:
        text = f.read()

    out_path = os.path.join(COMPRESSED_FOLDER, filename + '.huff')
    compress_to_file(text, out_path)

    return render_template(
        'index.html',
        text_compressed="✅ Text compressed",
        text_compressed_path=out_path
    )


# ---------------- TEXT DECOMPRESSION ----------------
@app.route('/decompress_text', methods=['POST'])
def decompress_text():
    file = request.files.get('file')

    if not file or file.filename == '':
        return render_template('index.html', text_decompressed="❌ No file selected")

    filename = secure_filename(file.filename)
    path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(path)

    text = huffman_decompress(path)

    out_path = os.path.join(
        COMPRESSED_FOLDER,
        filename.replace('.huff', '_decompressed.txt')
    )

    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(text)

    return render_template(
        'index.html',
        text_decompressed="✅ Text decompressed",
        text_decompressed_path=out_path
    )


# ---------------- IMAGE COMPRESSION ----------------
@app.route('/compress_image', methods=['POST'])
def compress_image():
    file = request.files.get('file')

    if not file or file.filename == '':
        return render_template('index.html', image_compressed="❌ No file selected")

    filename = secure_filename(file.filename)

    input_path = os.path.join(UPLOAD_FOLDER, filename)
    name, _ = os.path.splitext(filename)
    output_path = os.path.join(COMPRESSED_FOLDER, name + "_compressed.jpg")

    file.save(input_path)

    try:
        compress_image_dct(input_path, output_path)
    except Exception as e:
        return render_template('index.html', image_compressed=f"❌ {e}")

    return render_template(
        'index.html',
        image_compressed="✅ Image compressed",
        image_compressed_path=output_path
    )


# ---------------- VIDEO COMPRESSION ----------------
@app.route('/compress_video', methods=['POST'])
def compress_video_route():
    file = request.files.get('file')

    if not file or file.filename == '':
        return render_template('index.html', video_compressed="❌ No file selected")

    filename = secure_filename(file.filename)

    in_path = os.path.join(UPLOAD_FOLDER, filename)

    name, _ = os.path.splitext(filename)
    out_path = os.path.join(COMPRESSED_FOLDER, name + "_compressed.mp4")

    file.save(in_path)

    try:
        compress_video(in_path, out_path)
    except Exception as e:
        return render_template('index.html', video_compressed=f"❌ {e}")

    return render_template(
        'index.html',
        video_compressed="✅ Video compressed",
        video_compressed_path=out_path
    )


# ---------------- DOWNLOAD ----------------
@app.route('/download')
def download():
    path = request.args.get('path')
    return send_file(path, as_attachment=True)


# ---------------- RUN ----------------
if __name__ == '__main__':
    app.run(debug=True)