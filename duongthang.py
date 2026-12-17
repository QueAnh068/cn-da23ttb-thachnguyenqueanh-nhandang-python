import cv2
import numpy as np

# Tạo ảnh nền đen kích thước 800x600
img = np.zeros((600, 800, 3), dtype=np.uint8)

# 1. Đường ngang
cv2.line(img, (100, 80), (300, 80), (255, 255, 255), 3)

# 2. Đường dọc
cv2.line(img, (400, 40), (400, 200), (255, 255, 255), 3)

# 3. Đường dài (đường chéo)
cv2.line(img, (100, 250), (650, 350), (255, 255, 255), 3)

# 4. Đường ngắn
cv2.line(img, (150, 420), (190, 440), (255, 255, 255), 3)

# 5. Đường nét đứt
start_x = 300
end_x = 650
y = 450
dash_length = 20
gap = 15

for x in range(start_x, end_x, dash_length + gap):
    x_end = min(x + dash_length, end_x)
    cv2.line(img, (x, y), (x_end, y), (255, 255, 255), 3)

# 6. Các đường song song (tối đa 1 cặp)
cv2.line(img, (100, 520), (300, 520), (255, 255, 255), 3)
cv2.line(img, (100, 550), (300, 550), (255, 255, 255), 3)

# Hiển thị ảnh
cv2.imshow("Cac loai duong thang", img)

# Lưu ảnh
cv2.imwrite("cac_loai_duong.jpg", img)

cv2.waitKey(0)
cv2.destroyAllWindows()