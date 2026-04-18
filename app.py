from flask import Flask, request, jsonify, render_template
from utils.extractor import extract_text
from utils.detector import detect_plagiarism
from utils.image_similarity import compare_images
import os

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 32 * 1024 * 1024  # 32MB

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

TEXT_EXTENSIONS  = {'pdf', 'docx', 'doc', 'txt', 'py', 'js', 'cpp', 'java', 'c', 'ts', 'cs'}
IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp', 'tiff', 'webp'}
ALL_EXTENSIONS   = TEXT_EXTENSIONS | IMAGE_EXTENSIONS

def get_ext(filename):
    return filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''

def allowed_file(filename):
    return get_ext(filename) in ALL_EXTENSIONS

def is_image(filename):
    return get_ext(filename) in IMAGE_EXTENSIONS


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/detect', methods=['POST'])
def detect():
    if 'file1' not in request.files or 'file2' not in request.files:
        return jsonify({'error': 'Two files are required'}), 400

    file1 = request.files['file1']
    file2 = request.files['file2']

    if not (allowed_file(file1.filename) and allowed_file(file2.filename)):
        return jsonify({'error': 'Unsupported file type'}), 400

    path1 = os.path.join(app.config['UPLOAD_FOLDER'], 'doc1_' + file1.filename)
    path2 = os.path.join(app.config['UPLOAD_FOLDER'], 'doc2_' + file2.filename)
    file1.save(path1)
    file2.save(path2)

    both_images = is_image(file1.filename) and is_image(file2.filename)

    try:
        if both_images:
            result = compare_images(path1, path2)
            try:
                text1 = extract_text(path1)
                text2 = extract_text(path2)
                if len(text1.strip()) > 20 and len(text2.strip()) > 20:
                    text_result = detect_plagiarism(text1, text2)
                    result['text_similarity'] = text_result['overall_similarity']
                    result['text_verdict'] = text_result['verdict']
                    result['matching_passages'] = text_result.get('matching_passages', [])
                    result['has_text_comparison'] = True
                else:
                    result['has_text_comparison'] = False
            except Exception:
                result['has_text_comparison'] = False
            return jsonify(result)

        text1 = extract_text(path1)
        text2 = extract_text(path2)

        if not text1.strip() or not text2.strip():
            return jsonify({'error': 'Could not extract text from one or both files'}), 400

        result = detect_plagiarism(text1, text2)
        result['text1_preview'] = text1[:500]
        result['text2_preview'] = text2[:500]
        return jsonify(result)

    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        for p in [path1, path2]:
            if os.path.exists(p):
                os.remove(p)


@app.route('/api/detect-text', methods=['POST'])
def detect_text():
    data = request.get_json()
    text1 = data.get('text1', '').strip()
    text2 = data.get('text2', '').strip()

    if not text1 or not text2:
        return jsonify({'error': 'Both text fields are required'}), 400

    result = detect_plagiarism(text1, text2)
    return jsonify(result)


if __name__ == '__main__':
    app.run(debug=True)
