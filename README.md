# 🔍 NHẬN DẠNG ĐƯỜNG THẲNG VÀ ĐƯỜNG TRÒN TRONG ẢNH

\<p align="center">   \<img src="[https://img.shields.io/badge/Python-3.x-blue?logo=python](https://img.shields.io/badge/Python-3.x-blue?logo=python)" />   \<img src="[https://img.shields.io/badge/OpenCV-Image%20Processing-green?logo=opencv](https://img.shields.io/badge/OpenCV-Image%20Processing-green?logo=opencv)" />   \<img src="[https://img.shields.io/badge/Flask-Web%20Framework-black?logo=flask](https://img.shields.io/badge/Flask-Web%20Framework-black?logo=flask)" />   \<img src="[https://img.shields.io/badge/Status-Completed-success](https://img.shields.io/badge/Status-Completed-success)" /> \</p>

## 📌 1. Giới thiệu đề tài

**Nhận dạng đường thẳng và đường tròn trong ảnh** là đề tài nghiên cứu và xây dựng ứng dụng xử lý ảnh sử dụng ngôn ngữ lập trình Python và thư viện OpenCV.

Ứng dụng cho phép người dùng tải hình ảnh lên hệ thống, thực hiện nhận dạng các đối tượng hình học bao gồm đường thẳng và đường tròn. Kết quả xử lý được hiển thị trực quan trên giao diện website xây dựng bằng Flask.

Thông qua đề tài, người thực hiện có cơ hội tìm hiểu và vận dụng các kỹ thuật xử lý ảnh số, đặc biệt là phương pháp biến đổi Hough trong việc phát hiện các đối tượng hình học.

## 🎯 2. Mục tiêu đề tài

- Tìm hiểu các kiến thức cơ bản về xử lý ảnh số.
- Nghiên cứu phương pháp phát hiện đường thẳng bằng Hough Line Transform.
- Nghiên cứu phương pháp phát hiện đường tròn bằng Hough Circle Transform.
- Xây dựng ứng dụng nhận dạng đường thẳng và đường tròn bằng Python và OpenCV.
- Thiết kế giao diện website thân thiện, dễ sử dụng bằng Flask.
- Hiển thị kết quả nhận dạng trực quan trên hệ thống.

## 🛠️ 3. Công nghệ sử dụng

| Công nghệ  | Mô tả                                    |
| ---------- | ---------------------------------------- |
| Python     | Ngôn ngữ lập trình chính                 |
| OpenCV     | Thư viện xử lý ảnh và nhận dạng hình học |
| NumPy      | Hỗ trợ xử lý ma trận và dữ liệu ảnh      |
| Flask      | Framework xây dựng ứng dụng web          |
| HTML5      | Xây dựng cấu trúc giao diện              |
| CSS3       | Thiết kế và định dạng giao diện          |
| Bootstrap  | Hỗ trợ thiết kế giao diện website        |
| JavaScript | Xử lý các thao tác tương tác             |

## ⚙️ 4. Chức năng chính

| STT | Chức năng             | Mô tả                                               |
| :-: | --------------------- | --------------------------------------------------- |
|  1  | Tải ảnh lên           | Cho phép người dùng chọn hình ảnh từ máy tính       |
|  2  | Xử lý ảnh             | Kiểm tra, chuyển đổi và tiền xử lý ảnh đầu vào      |
|  3  | Nhận dạng đường thẳng | Phát hiện các đoạn thẳng xuất hiện trong ảnh        |
|  4  | Nhận dạng đường tròn  | Xác định tâm và bán kính của các đường tròn         |
|  5  | Hiển thị kết quả      | Trực quan hóa các đối tượng được nhận dạng trên ảnh |

## 🧠 5. Phương pháp xử lý ảnh

### 5.1. Phát hiện đường thẳng – Hough Line Transform

Sử dụng phương pháp Probabilistic Hough Line Transform thông qua hàm `cv2.HoughLinesP()` của thư viện OpenCV để phát hiện các đoạn thẳng trong ảnh.

**Các tham số sử dụng:**

| Tham số       | Giá trị | Ý nghĩa                                         |
| ------------- | :-----: | ----------------------------------------------- |
| threshold     |    50   | Ngưỡng tích lũy để xác định đường thẳng         |
| minLineLength |    80   | Độ dài tối thiểu của đoạn thẳng                 |
| maxLineGap    |    15   | Khoảng cách tối đa giữa các đoạn thẳng được nối |

### 5.2. Phát hiện đường tròn – Hough Circle Transform

Sử dụng phương pháp Hough Circle Transform thông qua hàm `cv2.HoughCircles()` để xác định vị trí tâm và bán kính của các đường tròn trong ảnh.

**Các tham số sử dụng:**

| Tham số   | Giá trị | Ý nghĩa                                          |
| --------- | :-----: | ------------------------------------------------ |
| dp        |    1    | Tỷ lệ phân giải giữa ảnh tích lũy và ảnh đầu vào |
| minDist   |    35   | Khoảng cách tối thiểu giữa tâm hai đường tròn    |
| param1    |   100   | Ngưỡng trên của thuật toán Canny                 |
| param2    |    30   | Ngưỡng tích lũy để xác định đường tròn           |
| minRadius |    30   | Bán kính tối thiểu                               |
| maxRadius |   120   | Bán kính tối đa                                  |

## 🚀 6. Cài đặt và chạy chương trình

### Bước 1. Clone repository

```bash
git clone https://github.com/QueAnh068/cn-da23ttb-thachnguyenqueanh-nhandang-python.git
```

### Bước 2. Di chuyển vào thư mục dự án

```bash
cd cn-da23ttb-thachnguyenqueanh-nhandang-python
```

### Bước 3. Cài đặt thư viện cần thiết

```bash
pip install opencv-python numpy flask
```

### Bước 4. Khởi chạy chương trình

```bash
python app.py
```

### Bước 5. Truy cập ứng dụng

Mở trình duyệt và truy cập địa chỉ:

[**http://127.0.0.1:5000**](http://127.0.0.1:5000)

> **Yêu cầu:** Máy tính cần cài đặt Python và kết nối Internet để cài đặt các thư viện cần thiết.

## ⚠️ 7. Hạn chế của đề tài

- Kết quả nhận dạng phụ thuộc vào chất lượng và độ rõ nét của hình ảnh đầu vào.
- Các tham số xử lý cần được điều chỉnh phù hợp với từng loại ảnh.
- Có thể gặp khó khăn khi hình ảnh chứa nhiều nhiễu hoặc các đối tượng bị che khuất.
- Chưa đảm bảo nhận dạng chính xác trong mọi điều kiện ánh sáng và hình ảnh phức tạp.

## 🔮 8. Hướng phát triển

- Cải thiện khả năng nhận dạng đối với hình ảnh có nhiều nhiễu.
- Tối ưu các tham số xử lý nhằm nâng cao độ chính xác.
- Mở rộng khả năng nhận dạng thêm các hình dạng hình học khác.
- Bổ sung chức năng xử lý nhiều hình ảnh.
- Cải thiện giao diện và trải nghiệm người dùng.

## 👨‍🎓 9. Thông tin sinh viên

| Thông tin               | Nội dung                                      |
| ----------------------- | --------------------------------------------- |
| **Sinh viên thực hiện** | Thạch Nguyễn Quế Anh                          |
| **Mã lớp**              | DA23TTB                                       |
| **Trường**              | Trường Đại học Trà Vinh                       |
| **Tên đề tài**          | Nhận dạng đường thẳng và đường tròn trong ảnh |
| **Ngôn ngữ lập trình**  | Python                                        |
| **Thư viện chính**      | OpenCV, NumPy                                 |
| **Framework**           | Flask                                         |

---

\<p align="center">
&#x20; \<b>ĐỒ ÁN CHUYÊN NGÀNH\</b>\<br/>
&#x20; Trường Đại học Trà Vinh
&#x20; \<br/>\<br/>
&#x20; ⭐ \<i>Thank you for visiting my project!\</i>
\</p>
