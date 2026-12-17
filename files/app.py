from flask import Flask, render_template, request, jsonify
import os
import uuid
import base64
import binascii

from nhan_dang import nhan_dang_anh
from camera import nhan_dang_net_ve

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024        # giới hạn 10 MB mỗi request

# Dùng đường dẫn tuyệt đối để chạy từ thư mục nào cũng được
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
RESULT_FOLDER = os.path.join(BASE_DIR, "static", "results")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULT_FOLDER, exist_ok=True)

ANH_HOP_LE = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
DAU_BASE64 = {"data:image/png;base64,": ".png", "data:image/jpeg;base64,": ".jpg"}


@app.errorhandler(413)
def file_qua_lon(_):
    return jsonify({"error": "Dữ liệu quá lớn (tối đa 10 MB)!"}), 413


# Trang chính
@app.route("/")
def index():
    return render_template("index.html")


# Nhận ảnh từ Web và thực hiện nhận dạng
@app.route("/recognize", methods=["POST"])
def recognize():
    file = request.files.get("image")
    if file is None or file.filename == "":
        return jsonify({"error": "Chưa chọn ảnh!"}), 400

    duoi = os.path.splitext(file.filename)[1].lower()
    if duoi not in ANH_HOP_LE:
        return jsonify({"error": "Chỉ nhận ảnh JPG, PNG, BMP hoặc WEBP!"}), 400

    file_id = str(uuid.uuid4())
    input_path = os.path.join(UPLOAD_FOLDER, file_id + "_input" + duoi)   # giữ đúng đuôi file
    result_name = file_id + "_result.jpg"
    result_path = os.path.join(RESULT_FOLDER, result_name)

    file.save(input_path)
    try:
        result = nhan_dang_anh(input_path, result_path)
    except ValueError as e:                    # ảnh hỏng / không có nét vẽ: lỗi do người dùng
        return jsonify({"error": str(e)}), 400
    except Exception as e:                     # lỗi không lường trước: lỗi phía server
        app.logger.exception("Lỗi nhận dạng ảnh")
        return jsonify({"error": "Lỗi khi nhận dạng: " + str(e)}), 500
    finally:
        if os.path.exists(input_path):         # không để ảnh tải lên chất đống
            os.remove(input_path)

    return jsonify({
        "result_image": "/static/results/" + result_name,
        "duong_thang": result["duong_thang"],
        "hinh_tron": result["hinh_tron"]
    })


# Nhận các điểm vẽ từ camera
@app.route("/recognize-drawing", methods=["POST"])
def recognize_drawing():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("points"), list) or not data["points"]:
        return jsonify({"error": "Không có điểm vẽ!"}), 400

    result = nhan_dang_net_ve(data["points"])
    return jsonify({"result": result})


# Lưu ảnh vẽ từ camera
@app.route("/save-camera", methods=["POST"])
def save_camera():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("image"), str):
        return jsonify({"error": "Không có ảnh!"}), 400

    # Chỉ chấp nhận chuỗi dạng "data:image/png;base64,...."
    image = data["image"]
    duoi = next((d for dau, d in DAU_BASE64.items() if image.startswith(dau)), None)
    if duoi is None:
        return jsonify({"error": "Ảnh không đúng định dạng!"}), 400

    try:
        image_bytes = base64.b64decode(image.split(",", 1)[1], validate=True)
    except (binascii.Error, ValueError):
        return jsonify({"error": "Dữ liệu ảnh bị lỗi!"}), 400

    filename = "camera_" + str(uuid.uuid4()) + duoi
    with open(os.path.join(RESULT_FOLDER, filename), "wb") as f:
        f.write(image_bytes)

    return jsonify({"image": "/static/results/" + filename})


# Chạy Flask
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
