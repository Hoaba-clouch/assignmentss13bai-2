# API Hệ thống Đặt chỗ Dịch vụ Chăm sóc Thú cưng (Pet Boarding Slots)

## Giới thiệu
Ứng dụng này cung cấp một API RESTful để quản lý các khoang chuồng lưu trú thú cưng (Boarding Slots) sử dụng FastAPI, SQLAlchemy và MySQL. API cho phép thực hiện các thao tác CRUD (Create, Read, Update, Delete) đối với thông tin khoang chuồng, bao gồm mã số khoang, kích thước phòng, giá thuê mỗi ngày và trạng thái. Ứng dụng tuân thủ các quy tắc nghiệp vụ về kiểm tra dữ liệu đầu vào và định dạng phản hồi chuẩn hóa với 6 trường bắt buộc.

## Chức năng
Các API đã được triển khai bao gồm:

*   **POST /boarding-slots**: Thêm một khoang lưu trú mới.
*   **GET /boarding-slots**: Lấy danh sách tất cả các khoang lưu trú hiện có.
*   **GET /boarding-slots/{slot_id}**: Lấy thông tin chi tiết của một khoang lưu trú cụ thể theo ID.
*   **PUT /boarding-slots/{slot_id}**: Cập nhật thông tin của một khoang lưu trú hiện có (hỗ trợ cập nhật từng phần).
*   **DELETE /boarding-slots/{slot_id}**: Xóa một khoang lưu trú khỏi hệ thống.

## Quy tắc xử lý và ràng buộc
*   `slot_number`: Phải là duy nhất, không được trùng lặp.
*   `price_per_day`: Phải là số thực lớn hơn 0.
*   `room_size`: Chỉ chấp nhận các giá trị: `SMALL`, `MEDIUM`, `LARGE`.
*   `status`: Chỉ chấp nhận các giá trị: `VACANT`, `OCCUPIED`.
*   Tất cả các phản hồi (thành công hoặc lỗi) đều tuân thủ cấu trúc JSON chuẩn gồm các trường: `statusCode`, `message`, `error`, `data`, `path`, `timestamp`.
*   Xử lý lỗi cơ sở dữ liệu (ví dụ: trùng khóa chính, lỗi server) được bọc trong `try...except` và trả về thông báo lỗi thân thiện, không tiết lộ thông tin nội bộ.

## Hướng dẫn chạy chương trình

### 1. Cài đặt Python và MySQL
Đảm bảo bạn đã cài đặt Python (phiên bản 3.8+) và một máy chủ MySQL trên hệ thống của mình.

### 2. Tạo cơ sở dữ liệu
Tạo một cơ sở dữ liệu MySQL mới. Ví dụ:
```sql
CREATE DATABASE pet_boarding_db;
```

### 3. Clone repository (Nếu có)
```bash
git clone <your-repo-url>
cd <your-repo-directory>
```

### 4. Cài đặt các thư viện cần thiết
Tạo một môi trường ảo và cài đặt các dependencies từ `requirements.txt`:
```bash
python -m venv venv
./venv/bin/activate  # Trên Linux/macOS
venv\Scripts\activate # Trên Windows
pip install -r requirements.txt
```

### 5. Cấu hình cơ sở dữ liệu
Mở file `database.py` và cập nhật chuỗi kết nối MySQL với thông tin của bạn:
```python
DATABASE_URL = 