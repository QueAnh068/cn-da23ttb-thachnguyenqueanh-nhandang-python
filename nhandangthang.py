import cv2
import numpy as np
import os
import math

def nhan_dang_duong_thang(image_path, result_path):
    # Đọc ảnh
    image = cv2.imread(image_path)
    if image is None:
        raise ValueError("Không đọc được ảnh! Hãy chọn ảnh hợp lệ.")

    # Tiền xử lý ảnh cho đường thẳng
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 50, 150)

    # Nhận dạng các đoạn thẳng
    lines = cv2.HoughLinesP(
        edges,
        rho=1,
        theta=np.pi / 180,
        threshold=15,
        minLineLength=10,
        maxLineGap=2
    )

    # Gộp các đoạn thẳng trùng nhau
    duong_thang = []
    if lines is not None:
        for line in lines:
            x1, y1, x2, y2 = map(int, line[0])
            dx = x2 - x1
            dy = y2 - y1
            length = math.hypot(dx, dy)
            if length < 1:
                continue
            angle = math.atan2(dy, dx)
            angle = angle % math.pi

            # Tâm đoạn thẳng
            mx = (x1 + x2) / 2
            my = (y1 + y2) / 2

            # Chiếu hai đầu mút lên hướng của đường thẳng
            ux = math.cos(angle)
            uy = math.sin(angle)
            t1 = x1 * ux + y1 * uy
            t2 = x2 * ux + y2 * uy
            start = min(t1, t2)
            end = max(t1, t2)

            # Khoảng cách vuông góc đến đường thẳng
            offset = -mx * uy + my * ux
            found = False

            for group in duong_thang:
                angle_diff = abs(angle - group["angle"])
                angle_diff = min(angle_diff, math.pi - angle_diff)

                # So sánh hướng và vị trí của hai đoạn
                if angle_diff > math.radians(5):
                    continue
                if abs(offset - group["offset"]) > 20:
                    continue

                # Kiểm tra hai đoạn có gần hoặc chồng lấn không
                if start > group["end"] + 2:
                    continue
                if end < group["start"] - 2:
                    continue

                # Gộp đoạn thẳng vào nhóm hiện có
                group["start"] = min(group["start"], start)
                group["end"] = max(group["end"], end)
                group["segments"].append((x1, y1, x2, y2))
                found = True
                break

            if not found:
                duong_thang.append({
                    "angle": angle,
                    "offset": offset,
                    "start": start,
                    "end": end,
                    "segments": [(x1, y1, x2, y2)]
                })

    # Vẽ và đếm các đường thẳng sau khi gộp
    so_duong = 0

    for group in duong_thang:
        # Tính đường thẳng đại diện từ các đoạn trong nhóm
        pts = []

        for x1, y1, x2, y2 in group["segments"]:
            pts.append([x1, y1])
            pts.append([x2, y2])

        pts = np.array(pts, dtype=np.float32)

        vx, vy, x0, y0 = cv2.fitLine(
            pts, cv2.DIST_L2, 0, 0.01, 0.01
        ).flatten()

        # Chiếu các điểm lên đường thẳng đại diện
        t = (pts[:, 0] - x0) * vx + (pts[:, 1] - y0) * vy

        p1 = (
            int(x0 + vx * t.min()),
            int(y0 + vy * t.min())
        )
        p2 = (
            int(x0 + vx * t.max()),
            int(y0 + vy * t.max())
        )

        # Bỏ các đường quá ngắn
        if math.hypot(p2[0] - p1[0], p2[1] - p1[1]) < 10:
            continue

        cv2.line(image, p1, p2, (0, 255, 0), 2)
        so_duong += 1

    # Lưu ảnh kết quả
    folder = os.path.dirname(result_path)
    if folder:
        os.makedirs(folder, exist_ok=True)

    if not cv2.imwrite(result_path, image):
        raise ValueError("Không lưu được ảnh kết quả!")

    return {
        "duong_thang": so_duong,
        "hinh_tron": 0
    }