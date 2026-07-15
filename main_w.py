import os
import uuid

import cv2
import numpy as np
from werkzeug.utils import secure_filename
from flask_cors import CORS
from classes import main
from flask import Flask, render_template, url_for, request, session, make_response, jsonify

app = Flask(__name__)
CORS(app)
app.config['SECRET_KEY'] = 'yandexlyceum_secret_key'
UPLOAD_FOLDER = 'static/uploads'
RESULT_FOLDER = 'static/results'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['RESULT_FOLDER'] = RESULT_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULT_FOLDER, exist_ok=True)


def cleanup_uploads(folder, keep_last=2):
    files = [os.path.join(folder, f) for f in os.listdir(folder)
             if os.path.isfile(os.path.join(folder, f))]
    files.sort(key=lambda x: os.path.getmtime(x))
    for file_path in files[:-keep_last]:
        try:
            os.remove(file_path)
        except Exception as e:
            print(f"Ошибка удаления {file_path}: {e}")


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def clear_fon_black(path, save):
    image = cv2.imread(path)
    mask = np.zeros(image.shape[:2], np.uint8)
    bgdModel = np.zeros((1, 65), np.float64)
    fgdModel = np.zeros((1, 65), np.float64)

    rect = (10, 10, image.shape[1] - 50, image.shape[0] - 50)

    cv2.grabCut(image, mask, rect, bgdModel, fgdModel, 5, cv2.GC_INIT_WITH_RECT)
    mask2 = np.where((mask == 2) | (mask == 0), 0, 1).astype('uint8')
    image = image * mask2[:, :, np.newaxis]
    alpha_channel = mask2 * 255
    rgba = cv2.merge((*cv2.split(image), alpha_channel))
    cv2.imwrite(save, rgba)
    return save


@app.route('/get_res', methods=['POST'])
def receive_coordinates():
    data = request.get_json()

    if not data:
        return jsonify({"status": "error", "message": "Данные не получены"}), 400

    x = data.get('x')
    y = data.get('y')
    width = data.get('width')
    height = data.get('height')

    if x is None or y is None or width is None or height is None:
        return jsonify({"status": "error", "message": "Неполные данные"}), 400

    print(f"Получены координаты: X={x}, Y={y}")
    print(f"Размеры области: {width}x{height}")


    return jsonify({
        "status": "success",
        "message": f"Координаты {x}, {y} успешно приняты сервером Flask"
    })


@app.route('/', methods=['GET', 'POST'])
def home():
    form = main()
    file_url = None
    file_res = None
    mess = None
    if request.method == 'POST':
        if form.get_image.data:
            file = form.get_image.data
            if file.filename == '':
                mess = "Файл не выбран"
            elif not allowed_file(file.filename):
                mess = "Не поддерживаемый формат"
            else:
                cleanup_uploads(app.config['UPLOAD_FOLDER'], keep_last=1)
                cleanup_uploads(app.config['RESULT_FOLDER'], keep_last=1)
                original_name = secure_filename(file.filename)
                unique_name = f"{uuid.uuid4().hex}_{original_name}"
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_name)
                file.save(file_path)
                file_url = url_for('static', filename=f'uploads/{unique_name}')
                mess = "Файл успешно загружен"


    return render_template('main.html', title='Home', form=form, file=file_url, mess=mess, file_res=file_res)

if __name__ == '__main__':
    app.run(port=5000, host='0.0.0.0', debug=True)