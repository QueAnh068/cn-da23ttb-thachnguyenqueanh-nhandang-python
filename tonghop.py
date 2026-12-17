
import cv2
import numpy as np
import os

# Kích thước ảnh
width, height = 1200, 900

# Tạo nền đen
image = np.zeros((height, width, 3), dtype=np.uint8)

WHITE = (255, 255, 255)

# 1. HÌNH TAM GIÁC
triangle = np.array([
    [100, 100],
    [300, 100],
    [200, 280]
], np.int32)

cv2.polylines(image, [triangle], True, WHITE, 3)

# 2. HÌNH VUÔNG
cv2.rectangle(image, (400, 80), (600, 280), WHITE, 3)

# 3. HÌNH CHỮ NHẬT
cv2.rectangle(image, (700, 100), (1100, 250), WHITE, 3)

# 4. HÌNH THOI
diamond = np.array([
    [200, 350],
    [350, 450],
    [200, 550],
    [50, 450]
], np.int32)

cv2.polylines(image, [diamond], True, WHITE, 3)

# 5. HÌNH NGŨ GIÁC
pentagon = np.array([
    [500, 350],
    [650, 420],
    [620, 580],
    [380, 580],
    [350, 420]
], np.int32)

cv2.polylines(image, [pentagon], True, WHITE, 3)

# 6. HÌNH LỤC GIÁC
hexagon = np.array([
    [850, 350],
    [1000, 350],
    [1080, 450],
    [1000, 550],
    [850, 550],
    [770, 450]
], np.int32)

cv2.polylines(image, [hexagon], True, WHITE, 3)

# 7. ĐƯỜNG ZICZAC
zigzag = np.array([
    [50, 680],
    [150, 600],
    [250, 680],
    [350, 600],
    [450, 680],
    [550, 600]
], np.int32)

cv2.polylines(image, [zigzag], False, WHITE, 3)

# 8. ĐƯỜNG GẤP KHÚC
polyline = np.array([
    [700, 650],
    [800, 750],
    [900, 620],
    [1000, 750],
    [1100, 650]
], np.int32)

cv2.polylines(image, [polyline], False, WHITE, 3)

# 9. HÌNH TAM GIÁC NGƯỢC
triangle2 = np.array([
    [700, 820],
    [900, 820],
    [800, 680]
], np.int32)

cv2.polylines(image, [triangle2], True, WHITE, 3)

# Lưu ảnh
cv2.imwrite("test_shapes.jpg", image)

# Hiển thị
cv2.imshow("Geometric Shapes Test", image)

cv2.waitKey(0)
cv2.destroyAllWindows()

print("Da tao anh kiem thu thanh cong!")
