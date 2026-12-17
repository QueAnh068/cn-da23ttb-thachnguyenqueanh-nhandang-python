"""
import cv2
import numpy as np
import os
import math

def nhan_dang_anh(
    image_path,
    result_path,
    threshold=35,
    minLineLength=70,
    maxLineGap=5,
    minDist=40,
    param1=100,
    param2=30,
    minRadius=10,
    maxRadius=200
):
    # Đọc ảnh
    image = cv2.imread(image_path)

    if image is None:
        raise ValueError("Không đọc được ảnh! Hãy chọn ảnh hợp lệ.")

    # Kiểm tra bán kính
    if minRadius > maxRadius:
        raise ValueError("Bán kính nhỏ nhất không được lớn hơn bán kính lớn nhất.")

    # Tiền xử lý ảnh
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # =====================================================
    # BƯỚC 1: NHẬN DẠNG ĐƯỜNG TRÒN
    # =====================================================
    blurred = cv2.GaussianBlur(gray, (5, 5), 1.5)

    circles = cv2.HoughCircles(
        blurred,
        cv2.HOUGH_GRADIENT,
        dp=1,
        minDist=minDist,
        param1=param1,
        param2=param2,
        minRadius=minRadius,
        maxRadius=maxRadius
    )

    so_tron = 0

    if circles is not None:
        circles = np.uint16(np.around(circles))

        for c in circles[0]:
            x, y, r = map(int, c)

            # Vẽ tâm và đường tròn
            cv2.circle(image, (x, y), 2, (0, 0, 255), 3)
            cv2.circle(image, (x, y), r, (255, 0, 0), 2)

            so_tron += 1

    # =====================================================
    # BƯỚC 2: PHÁT HIỆN BIÊN
    # =====================================================
    edges = cv2.Canny(gray, 50, 150)

    # =====================================================
    # BƯỚC 3: NHẬN DẠNG ĐƯỜNG THẲNG
    # =====================================================
    lines = cv2.HoughLinesP(
        edges,
        rho=1,
        theta=np.pi / 180,
        threshold=threshold,
        minLineLength=minLineLength,
        maxLineGap=maxLineGap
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

            angle = math.atan2(dy, dx) % math.pi

            # Tâm đoạn thẳng
            mx = (x1 + x2) / 2
            my = (y1 + y2) / 2

            # Chiếu hai đầu mút lên hướng đường thẳng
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

                if angle_diff > math.radians(5):
                    continue

                if abs(offset - group["offset"]) > 20:
                    continue

                if start > group["end"] + 2:
                    continue

                if end < group["start"] - 2:
                    continue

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

    # =====================================================
    # BƯỚC 4: VẼ VÀ ĐẾM ĐƯỜNG THẲNG
    # =====================================================
    so_duong = 0

    for group in duong_thang:
        pts = []

        for x1, y1, x2, y2 in group["segments"]:
            pts.append([x1, y1])
            pts.append([x2, y2])

        pts = np.array(pts, dtype=np.float32)

        vx, vy, x0, y0 = cv2.fitLine(
            pts, cv2.DIST_L2, 0, 0.01, 0.01
        ).flatten()

        t = (pts[:, 0] - x0) * vx + (pts[:, 1] - y0) * vy

        p1 = (
            int(x0 + vx * t.min()),
            int(y0 + vy * t.min())
        )

        p2 = (
            int(x0 + vx * t.max()),
            int(y0 + vy * t.max())
        )

        if math.hypot(p2[0] - p1[0], p2[1] - p1[1]) < 5:
            continue

        cv2.line(image, p1, p2, (0, 255, 0), 2)
        so_duong += 1

    # =====================================================
    # BƯỚC 5: LƯU ẢNH KẾT QUẢ
    # =====================================================
    folder = os.path.dirname(result_path)

    if folder:
        os.makedirs(folder, exist_ok=True)

    if not cv2.imwrite(result_path, image):
        raise ValueError("Không lưu được ảnh kết quả!")

    return {
        "duong_thang": so_duong,
        "hinh_tron": so_tron
    }
"""

import cv2
import numpy as np
import os
import math


def nhan_dang_anh(
    image_path,
    result_path,
    threshold=35,
    minLineLength=70,
    maxLineGap=5,
    minDist=40,
    param1=100,
    param2=30,
    minRadius=10,
    maxRadius=200,
    mergeGap=25
):
    # Đọc ảnh
    image = cv2.imread(image_path)

    if image is None:
        raise ValueError("Không đọc được ảnh! Hãy chọn ảnh hợp lệ.")

    if minRadius > maxRadius:
        raise ValueError(
            "Bán kính nhỏ nhất không được lớn hơn bán kính lớn nhất."
        )

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # =====================================================
    # BƯỚC 1: NHẬN DẠNG ĐƯỜNG TRÒN
    # =====================================================
    blurred = cv2.GaussianBlur(gray, (5, 5), 1.5)

    circles = cv2.HoughCircles(
        blurred,
        cv2.HOUGH_GRADIENT,
        dp=1,
        minDist=minDist,
        param1=param1,
        param2=param2,
        minRadius=minRadius,
        maxRadius=maxRadius
    )

    so_tron = 0

    # Tạo mặt nạ để loại bỏ đường tròn
    circle_mask = np.zeros(gray.shape, dtype=np.uint8)

    if circles is not None:
        circles = np.uint16(np.around(circles))

        for c in circles[0]:
            x, y, r = map(int, c)

            # Vẽ vùng loại bỏ đường tròn
            cv2.circle(
                circle_mask,
                (x, y),
                r + 8,
                255,
                -1
            )

            # Vẽ tâm và đường tròn lên ảnh kết quả
            cv2.circle(
                image,
                (x, y),
                2,
                (0, 0, 255),
                3
            )

            cv2.circle(
                image,
                (x, y),
                r,
                (255, 0, 0),
                2
            )

            so_tron += 1

    # =====================================================
    # BƯỚC 2: PHÁT HIỆN BIÊN
    # =====================================================
    edges = cv2.Canny(gray, 50, 150)

    # Loại bỏ các cạnh thuộc vùng đường tròn
    edges[circle_mask > 0] = 0

    # =====================================================
    # BƯỚC 3: NHẬN DẠNG ĐƯỜNG THẲNG
    # =====================================================
    lines = cv2.HoughLinesP(
        edges,
        rho=1,
        theta=np.pi / 180,
        threshold=threshold,
        minLineLength=minLineLength,
        maxLineGap=maxLineGap
    )

    # =====================================================
    # BƯỚC 4: GỘP CÁC ĐOẠN THẲNG
    # =====================================================
    duong_thang = []

    if lines is not None:
        for line in np.asarray(lines).reshape(-1, 4):
            x1, y1, x2, y2 = map(int, line)

            dx = x2 - x1
            dy = y2 - y1

            length = math.hypot(dx, dy)

            if length < 1:
                continue

            angle = math.atan2(dy, dx) % math.pi

            mx = (x1 + x2) / 2
            my = (y1 + y2) / 2

            ux = math.cos(angle)
            uy = math.sin(angle)

            t1 = x1 * ux + y1 * uy
            t2 = x2 * ux + y2 * uy

            start = min(t1, t2)
            end = max(t1, t2)

            offset = -mx * uy + my * ux

            found = False

            for group in duong_thang:
                angle_diff = abs(angle - group["angle"])
                angle_diff = min(
                    angle_diff,
                    math.pi - angle_diff
                )

                if angle_diff > math.radians(5):
                    continue

                if abs(offset - group["offset"]) > 20:
                    continue
                    """
                if start > group["end"] + 2:
                    continue

                if end < group["start"] - 2:
                    continue
                    """
                    
                # Tính khoảng cách giữa hai đoạn thẳng
                gap = max(
                    start - group["end"],
                    group["start"] - end,
                    0
                )

                # Chỉ gộp nếu khoảng cách không vượt quá mergeGap
                if gap > mergeGap:
                    continue

                group["start"] = min(
                    group["start"], start
                )

                group["end"] = max(
                    group["end"], end
                )

                group["segments"].append(
                    (x1, y1, x2, y2)
                )

                found = True
                break

            if not found:
                duong_thang.append({
                    "angle": angle,
                    "offset": offset,
                    "start": start,
                    "end": end,
                    "segments": [
                        (x1, y1, x2, y2)
                    ]
                })

    # =====================================================
    # BƯỚC 5: VẼ VÀ ĐẾM ĐƯỜNG THẲNG
    # =====================================================
    so_duong = 0

    for group in duong_thang:
        pts = []

        for x1, y1, x2, y2 in group["segments"]:
            pts.append([x1, y1])
            pts.append([x2, y2])

        pts = np.array(pts, dtype=np.float32)

        vx, vy, x0, y0 = cv2.fitLine(
            pts,
            cv2.DIST_L2,
            0,
            0.01,
            0.01
        ).flatten()

        t = (
            (pts[:, 0] - x0) * vx
            + (pts[:, 1] - y0) * vy
        )

        p1 = (
            int(x0 + vx * t.min()),
            int(y0 + vy * t.min())
        )

        p2 = (
            int(x0 + vx * t.max()),
            int(y0 + vy * t.max())
        )

        if math.hypot(
            p2[0] - p1[0],
            p2[1] - p1[1]
        ) < 5:
            continue

        cv2.line(
            image,
            p1,
            p2,
            (0, 255, 0),
            2
        )

        so_duong += 1


    # =====================================================
    # BƯỚC 6: LƯU ẢNH KẾT QUẢ
    # =====================================================
    folder = os.path.dirname(result_path)

    if folder:
        os.makedirs(folder, exist_ok=True)

    if not cv2.imwrite(result_path, image):
        raise ValueError("Không lưu được ảnh kết quả!")

    return {
        "duong_thang": so_duong,
        "hinh_tron": so_tron
    }
