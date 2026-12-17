
from flask import Flask, render_template, request, jsonify
import os
import uuid
import base64
import binascii

from nhan_dang import nhan_dang_anh
from camera import nhan_dang_net_ve

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

# Đường dẫn thư mục
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
RESULT_FOLDER = os.path.join(BASE_DIR, "static", "results")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULT_FOLDER, exist_ok=True)

ANH_HOP_LE = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

DAU_BASE64 = {
    "data:image/png;base64,": ".png",
    "data:image/jpeg;base64,": ".jpg"
}


# Hàm lấy và kiểm tra tham số từ thanh trượt
def lay_tham_so(name, default, min_value, max_value):
    try:
        value = int(request.form.get(name, default))
    except (TypeError, ValueError):
        value = default

    return max(min_value, min(value, max_value))


# Xử lý file quá dung lượng
@app.errorhandler(413)
def file_qua_lon(_):
    return jsonify({
        "error": "Dữ liệu quá lớn (tối đa 10 MB)!"
    }), 413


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
        return jsonify({
            "error": "Chỉ nhận ảnh JPG, PNG, BMP hoặc WEBP!"
        }), 400

    # Tạo tên file ngẫu nhiên
    file_id = str(uuid.uuid4())

    input_path = os.path.join(
        UPLOAD_FOLDER,
        file_id + "_input" + duoi
    )

    result_name = file_id + "_result.jpg"

    result_path = os.path.join(
        RESULT_FOLDER,
        result_name
    )

    file.save(input_path)

    try:
        # =========================================
        # LẤY THAM SỐ NHẬN DẠNG ĐƯỜNG THẲNG
        # =========================================

        threshold = lay_tham_so(
            "threshold", 35, 1, 200
        )

        minLineLength = lay_tham_so(
            "minLineLength", 70, 1, 500
        )

        maxLineGap = lay_tham_so(
            "maxLineGap", 5, 0, 100
        )

        # =========================================
        # LẤY THAM SỐ NHẬN DẠNG ĐƯỜNG TRÒN
        # =========================================

        minDist = lay_tham_so(
            "minDist", 40, 10, 150
        )

        param1 = lay_tham_so(
            "param1", 100, 50, 200
        )

        param2 = lay_tham_so(
            "param2", 30, 10, 80
        )

        minRadius = lay_tham_so(
            "minRadius", 10, 1, 100
        )

        maxRadius = lay_tham_so(
            "maxRadius", 200, 50, 400
        )

        # Kiểm tra bán kính
        if minRadius > maxRadius:
            return jsonify({
                "error": "Bán kính nhỏ nhất không được lớn hơn bán kính lớn nhất!"
            }), 400

        # =========================================
        # GỌI THUẬT TOÁN NHẬN DẠNG
        # =========================================

        result = nhan_dang_anh(
            input_path,
            result_path,

            # Tham số đường thẳng
            threshold=threshold,
            minLineLength=minLineLength,
            maxLineGap=maxLineGap,

            # Tham số đường tròn
            minDist=minDist,
            param1=param1,
            param2=param2,
            minRadius=minRadius,
            maxRadius=maxRadius
        )

    except ValueError as e:
        return jsonify({
            "error": str(e)
        }), 400

    except Exception as e:
        app.logger.exception("Lỗi nhận dạng ảnh")

        return jsonify({
            "error": "Lỗi khi nhận dạng: " + str(e)
        }), 500

    finally:
        # Xóa ảnh tải lên sau khi xử lý
        if os.path.exists(input_path):
            os.remove(input_path)

    # Trả kết quả về giao diện
    return jsonify({
        "result_image": "/static/results/" + result_name,
        "duong_thang": result["duong_thang"],
        "hinh_tron": result["hinh_tron"]
    })


# =============================================
# NHẬN CÁC ĐIỂM VẼ TỪ CAMERA
# =============================================

@app.route("/recognize-drawing", methods=["POST"])
def recognize_drawing():

    data = request.get_json(silent=True)

    if (
        not isinstance(data, dict)
        or not isinstance(data.get("points"), list)
        or not data["points"]
    ):
        return jsonify({
            "error": "Không có điểm vẽ!"
        }), 400

    result = nhan_dang_net_ve(data["points"])

    return jsonify({
        "result": result
    })


# =============================================
# LƯU ẢNH VẼ TỪ CAMERA
# =============================================

@app.route("/save-camera", methods=["POST"])
def save_camera():

    data = request.get_json(silent=True)

    if (
        not isinstance(data, dict)
        or not isinstance(data.get("image"), str)
    ):
        return jsonify({
            "error": "Không có ảnh!"
        }), 400

    image = data["image"]

    # Kiểm tra định dạng Base64
    duoi = next(
        (d for dau, d in DAU_BASE64.items() if image.startswith(dau)),
        None
    )

    if duoi is None:
        return jsonify({
            "error": "Ảnh không đúng định dạng!"
        }), 400

    try:
        image_bytes = base64.b64decode(
            image.split(",", 1)[1],
            validate=True
        )

    except (binascii.Error, ValueError):
        return jsonify({
            "error": "Dữ liệu ảnh bị lỗi!"
        }), 400

    filename = "camera_" + str(uuid.uuid4()) + duoi

    with open(os.path.join(RESULT_FOLDER, filename), "wb") as f:
        f.write(image_bytes)

    return jsonify({
        "image": "/static/results/" + filename
    })


# =============================================
# CHẠY FLASK
# =============================================

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
