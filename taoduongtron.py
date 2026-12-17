
import cv2
import numpy as np
import os

# Kích thước ảnh
width, height = 1000, 700

# Nền đen
image = np.zeros((height, width, 3), dtype=np.uint8)

WHITE = (255, 255, 255)

# 1. Đường tròn nhỏ
cv2.circle(image, (100, 100), 25, WHITE, 2)
cv2.circle(image, (220, 100), 40, WHITE, 2)
cv2.circle(image, (360, 100), 55, WHITE, 2)

# 2. Đường tròn lớn
cv2.circle(image, (550, 120), 85, WHITE, 2)
cv2.circle(image, (820, 120), 110, WHITE, 2)

# 3. Chỉ giữ một nhóm đường tròn đồng tâm
cv2.circle(image, (150, 380), 85, WHITE, 2)
cv2.circle(image, (150, 380), 45, WHITE, 2)

# 4. Các đường tròn nằm gần nhau nhưng không đồng tâm
cv2.circle(image, (400, 350), 40, WHITE, 2)
cv2.circle(image, (510, 350), 30, WHITE, 2)
cv2.circle(image, (620, 350), 50, WHITE, 2)

# 5. Đường tròn có độ dày khác nhau
cv2.circle(image, (800, 350), 50, WHITE, 1)
cv2.circle(image, (920, 350), 50, WHITE, 4)

# 6. Đường tròn nhỏ phía dưới
cv2.circle(image, (100, 600), 15, WHITE, 2)
cv2.circle(image, (230, 600), 25, WHITE, 2)
cv2.circle(image, (360, 600), 35, WHITE, 2)

# 7. Đường tròn tô kín
cv2.circle(image, (550, 580), 35, WHITE, -1)

# 8. Đường tròn lớn phía dưới
cv2.circle(image, (800, 580), 65, WHITE, 3)


# Lưu ảnh
cv2.imwrite("test_circles_black1.jpg", image)

# Hiển thị
cv2.imshow("Test Circles", image)
cv2.waitKey(0)
cv2.destroyAllWindows()

print("Da tao anh kiem thu duong tron!")
