import cv2
import numpy as np
import os

def nhan_dang_hinh_tron(image_path, result_path):
    # Đọc ảnh
    image = cv2.imread(image_path)
    if image is None:
        raise ValueError("Không đọc được ảnh! Hãy chọn ảnh hợp lệ.")

    # Tiền xử lý ảnh cho hình tròn (Dùng ảnh xám làm mờ, KHÔNG dùng Canny edges)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 1.5)

    # Nhận dạng hình tròn
    circles = cv2.HoughCircles(
        blurred, 
        cv2.HOUGH_GRADIENT,
        dp=1,
        minDist=40,           # Khoảng cách tối thiểu giữa các tâm (tăng lên để tránh 2 tâm gần nhau)
        param1=100,
        param2=25,            # Độ nhạy (hạ xuống 25 để dễ bắt các hình tròn hơn)
        minRadius=10,         # Giảm xuống 10 để bắt được các vòng tròn nhỏ
        maxRadius=200         # Tăng lên 200 để bắt được các vòng tròn lớn
    )

    so_tron = 0

    if circles is not None:
        circles = np.uint16(np.around(circles))
        so_tron = len(circles[0])

        for c in circles[0]:
            x, y, r = map(int, c)
            # Vẽ tâm hình tròn (màu đỏ)
            cv2.circle(image, (x, y), 2, (0, 0, 255), 3)
            # Vẽ đường viền hình tròn (màu xanh dương)
            cv2.circle(image, (x, y), r, (255, 0, 0), 2)

    # Lưu ảnh kết quả
    folder = os.path.dirname(result_path)
    if folder:
        os.makedirs(folder, exist_ok=True)

    if not cv2.imwrite(result_path, image):
        raise ValueError("Không lưu được ảnh kết quả!")

    return {
        "duong_thang": 0,
        "hinh_tron": so_tron
    }