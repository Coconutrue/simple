import os
import uuid
from PIL import Image
from rembg import remove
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

def notification():
    return jsonify({
        "status": "success",
        "message": f"Если область выделена корректно то обратка в среднем занимает от 10 до 25 секунд"
    })

def clear_fon_black(path, save, x, y, width, heigh):
    image = cv2.imread(path)
    mask = np.zeros(image.shape[:2], np.uint8)
    bgdModel = np.zeros((1, 65), np.float64)
    fgdModel = np.zeros((1, 65), np.float64)
    notification()
    rect = (int(x + 1), int(y + 1), int(x + width + 1), int(y + heigh + 1))
    cv2.grabCut(image, mask, rect, bgdModel, fgdModel, 5, cv2.GC_INIT_WITH_RECT)
    mask2 = np.where((mask == 2) | (mask == 0), 0, 1).astype('uint8')
    image = image * mask2[:, :, np.newaxis]
    alpha_channel = mask2 * 255
    rgba = cv2.merge((*cv2.split(image), alpha_channel))
    cv2.imwrite(save, rgba)
    return save



def crop_with_ai(image_path, save, x, y, w, h):
    img = Image.open(image_path)

    # Сначала вырезаем прямоугольник, переданный из JS
    cropped_box = img.crop((x, y, x + w, y + h))

    # Нейросеть удаляет фон, оставляя только объект по контуру
    result = remove(cropped_box)

    result.save(save)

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

    if 'file_path' not in session:
        return jsonify({"status": "error", "message": "Файл не найден"}), 400

    file_path = session['file_path']

    unique_result_name = f"result_{uuid.uuid4().hex}_{data.get('original_name')}"
    file_path_res = os.path.join(app.config['RESULT_FOLDER'], unique_result_name)

    result_path = crop_with_ai(file_path, file_path_res, x, y, width, height)
    session['result_path'] = result_path
    session['result_url'] = url_for('static', filename=f'results/{unique_result_name}')
    return jsonify({
        "status": "success",
        "message": "Изображение успешно обработано",
        "result_url": session['result_url']
    })

@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'GET' and not request.args:
        session.clear()
        for folder in [app.config['UPLOAD_FOLDER'], app.config['RESULT_FOLDER']]:
            if os.path.exists(folder):
                for f in os.listdir(folder):
                    file_path = os.path.join(folder, f)
                    try:
                        if os.path.isfile(file_path):
                            os.remove(file_path)
                    except Exception as e:
                        print(f"Ошибка удаления {file_path}: {e}")
    form = main()
    file_url = None
    file_res = None
    mess = None
    original_name = None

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

                session['original_name'] = original_name
                session['unique_name'] = unique_name
                session['file_path'] = file_path

                file_url = url_for('static', filename=f'uploads/{unique_name}')
                mess = "Файл успешно загружен"
        elif form.submit_back.data:
            session.clear()
            return render_template('main.html', title='Home', form=form, file=None,
                                   mess=None, file_res=None, original_name=None)

    if 'original_name' in session:
        original_name = session['original_name']
        file_url = url_for('static', filename=f'uploads/{session["unique_name"]}')
    if 'result_url' in session:
        file_res = session['result_url']
        mess = "Изображение обработано!"

    return render_template('main.html', title='Home', form=form, file=file_url,
                           mess=mess, file_res=file_res, original_name=original_name)

if __name__ == '__main__':
    app.run(port=5000, host='0.0.0.0', debug=True)