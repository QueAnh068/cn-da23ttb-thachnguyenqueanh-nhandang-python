# NHẬN DẠNG ĐƯỜNG THẲNG VÀ ĐƯỜNG TRÒN TRONG ẢNH

## 1. Giới thiệu đề tài

Đề tài **Nhận dạng đường thẳng và đường tròn trong ảnh** được thực hiện nhằm nghiên cứu và xây dựng ứng dụng xử lý ảnh sử dụng ngôn ngữ lập trình Python và thư viện OpenCV.

Ứng dụng cho phép người dùng tải hình ảnh lên hệ thống, thực hiện nhận dạng các đối tượng hình học bao gồm đường thẳng và đường tròn. Kết quả được hiển thị trực quan trên giao diện website được xây dựng bằng Flask.

## 2. Mục tiêu đề tài

- Tìm hiểu các kiến thức cơ bản về xử lý ảnh số.
- Nghiên cứu phương pháp phát hiện đường thẳng bằng Hough Line Transform.
- Nghiên cứu phương pháp phát hiện đường tròn bằng Hough Circle Transform.
- Xây dựng ứng dụng nhận dạng bằng Python và OpenCV.
- Thiết kế giao diện website thân thiện, dễ sử dụng.
- Hiển thị kết quả nhận dạng trực quan.

## 3. Công nghệ sử dụng

| Công nghệ | Mục đích |
|---|---|
| Python | Ngôn ngữ lập trình chính |
| OpenCV | Xử lý ảnh và nhận dạng hình học |
| NumPy | Xử lý dữ liệu ảnh |
| Flask | Xây dựng ứng dụng web |
| HTML5, CSS3 | Thiết kế giao diện |
| Bootstrap | Hỗ trợ thiết kế website |
| JavaScript | Xử lý tương tác |

## 4. Chức năng chính

- Tải hình ảnh từ máy tính lên hệ thống.
- Kiểm tra và xử lý hình ảnh đầu vào.
- Chuyển đổi ảnh sang ảnh xám.
- Tiền xử lý ảnh.
- Phát hiện đường thẳng trong ảnh.
- Phát hiện đường tròn trong ảnh.
- Hiển thị kết quả nhận dạng trực quan.

## 5. Phương pháp xử lý ảnh

### 5.1. Phát hiện đường thẳng

Sử dụng phương pháp Hough Line Transform thông qua hàm `cv2.HoughLinesP()` của OpenCV.

Các tham số sử dụng:

- `threshold = 50`
- `minLineLength = 80`
- `maxLineGap = 15`

### 5.2. Phát hiện đường tròn

Sử dụng phương pháp Hough Circle Transform thông qua hàm `cv2.HoughCircles()` của OpenCV.

Các tham số sử dụng:

- `dp = 1`
- `minDist = 35`
- `param1 = 100`
- `param2 = 30`
- `minRadius = 30`
- `maxRadius = 120`

## 6. Cài đặt và chạy chương trình

### Bước 1. Clone repository

```bash
git clone https://github.com/QueAnh068/cn-da23ttb-thachnguyenqueanh-nhandang-python.git
```

### Bước 2. Di chuyển vào thư mục dự án

```bash
cd cn-da23ttb-thachnguyenqueanh-nhandang-python
```

### Bước 3. Cài đặt thư viện

```bash
pip install opencv-python numpy flask
```

### Bước 4. Chạy chương trình

```bash
python app.py
```

### Bước 5. Truy cập ứng dụng

Mở trình duyệt và truy cập:

http://127.0.0.1:5000

**Yêu cầu:** Máy tính cần cài đặt Python và các thư viện cần thiết.

## 7. Hạn chế của đề tài

- Kết quả nhận dạng phụ thuộc vào chất lượng hình ảnh đầu vào.
- Các tham số xử lý cần được điều chỉnh phù hợp với từng loại ảnh.
- Có thể gặp khó khăn khi ảnh có nhiều nhiễu hoặc đối tượng bị che khuất.

## 8. Hướng phát triển

- Cải thiện khả năng nhận dạng đối với ảnh có nhiều nhiễu.
- Tối ưu tham số để nâng cao độ chính xác.
- Mở rộng khả năng nhận dạng các hình dạng hình học khác.
- Bổ sung chức năng xử lý nhiều ảnh.
- Cải thiện giao diện và trải nghiệm người dùng.

## 9. Thông tin sinh viên

| Thông tin | Nội dung |
|---|---|
| Sinh viên thực hiện | Thạch Nguyễn Quế Anh |
| Lớp | DA23TTB |
| Trường | Trường Đại học Trà Vinh |
| Đề tài | Nhận dạng đường thẳng và đường tròn trong ảnh |
| Ngôn ngữ lập trình | Python |
| Công nghệ | OpenCV, Flask |

---

**ĐỒ ÁN CHUYÊN NGÀNH – TRƯỜNG ĐẠI HỌC TRÀ VINH**
