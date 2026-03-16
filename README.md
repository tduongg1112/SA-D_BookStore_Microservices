# 🚀 BookStore Microservices Architecture (Assignment 5)

Dự án Hệ thống Quản lý Cửa tiệm Sách (BookStore) phát triển dưới dạng **Kiến trúc Microservices** bằng Python (Django REST Framework) và đóng gói bằng Docker.

Dự án bao gồm **12 Microservices độc lập**, tuân thủ nguyên tắc *Database per Service* (Mỗi service một Database riêng biệt) và tương tác với nhau thông qua HTTP/REST APIs. Toàn bộ người dùng đầu cuối (Web/Mobile) đều thông qua một cổng trung chuyển duy nhất là **API Gateway**.

---

## 🏗️ Cấu trúc Hệ thống (Structure)

Hệ thống được chia nhỏ thành 12 Services chạy trên 12 Containers riêng biệt.
Dưới đây là sơ đồ mapping Port và nhiệm vụ của từng service:

| Service Name | Port | Description / Responsibility |
| :--- | :--- | :--- |
| `api-gateway` | **8000** | Cổng giao tiếp duy nhất đón Request từ Client. Cung cấp Giao diện Frontend HTML/JS. |
| `staff-service` | 8001 | (Phụ trợ) Phân quyền và quản lý nhân sự. |
| `manager-service` | 8002 | (Phụ trợ) Phân quyền quản lý cấp cao. |
| `customer-service`| 8003 | Quản lý Customers. **Auto-call Cart Service** khi có khách đăng ký mới. |
| `catalog-service` | 8004 | (Phụ trợ) Quản lý thư mục, danh mục sách. |
| `book-service` | 8005 | Quản lý Sách (Title, Author, Price, Stock). |
| `cart-service` | 8006 | Quản lý Giỏ hàng và Item trong giỏ. **Call Book Service** để validate Sách. |
| `order-service` | 8007 | Xử lý Đặt hàng. Chịu trách nhiệm **Orchestration** gọi Pay và Ship. |
| `ship-service` | 8008 | Xác nhận và cập nhật trạng thái vận chuyển. |
| `pay-service` | 8009 | Giả lập cổng thanh toán & xác nhận biên lai. |
| `comment-rate` | 8010 | Đánh giá, bình luận sách độc lập. |
| `recommender-ai`| 8011 | Dịch vụ AI tính toán điểm gợi ý Sách hiển thị cho khách hàng. |

---

## ⚙️ Cơ chế hoạt động & Luồng Dữ liệu (Workflow & Mechanisms)

Dự án áp dụng chặt chẽ các Pattern của Microservices:

### 1. Inter-service Communication (REST Payload)
Khi một Khách hàng `POST` đăng ký User mới tại `customer-service` (Port 8003), dịch vụ này sẽ tự động bắn một request HTTP nội bộ (Backend-to-Backend) sang `cart-service` (Port 8006). Nhờ cơ chế này, giỏ hàng được tự động sinh ra hợp lệ mà không phụ thuộc chung một Database. 

*Tương tự, khi thêm sách vào giỏ ở `cart-service`, code sẽ gọi sang `book-service` để check tồn tại của sách.*

### 2. Saga Orchestration Pattern (Đặt hàng tập trung)
Để xử lý chu trình Check-out, dự án dùng mô hình **Orchestrator** đặt tại `order-service`:
- Đầu tiên, Order được khởi tạo (Status: `CREATED`).
- `order-service` liên hệ `pay-service` bằng HTTP Request truyền mã đơn và số tiền.
- Nếu Thanh toán trả về HTTP 200 (Success), `order-service` tiếp tục gọi sang `ship-service` để lên đơn vận chuyển.
- Cuối cùng, cập nhật trạng thái Order thành `SHIPPED` và trả kết quả gộp cho Client.

### 3. API-Gateway & Reverse Proxying
Tránh cho Frontend/Mobile Client phải nhớ cụm 12 cái IP/Port phức tạp, Cổng `api-gateway` ở port 8000 đóng vai trò điều phối. 
Mọi URL `http://localhost:8000/books/` hay `http://localhost:8000/carts/` đều được parse Regex tại file `urls.py` và gọi `requests.get()` tới thẳng địa chỉ mạng Docker nội bộ (`http://book-service:8000`, `http://cart-service:8000`...). Bổ sung thêm xử lý CORS Header cho Frontend.

---

## 🎨 Giao diện & Tính năng mở rộng (UI & Extended Features)
- Giao diện **Monochromatic Sleek UI**: View Frontend dùng Vanilla JS Fetch API và CSS tuỳ chỉnh (Bo góc, bóng đổ Shadow, responsive), được build trực tiếp bên trong `api-gateway` (Serve tại URL `/`).
- **Profile Edit (Bonus)** : `api-gateway` sử dụng riêng một Local DB SQLite để quản lý Table `Account`. Cho phép người dùng trực tiếp lưu Thông tin cá nhân, sửa đổi Bio tại đường dẫn `/profile/`.
- **UX Enhancement**: Tự động load Dropdown danh sách Khách hàng từ Database để chọn khi xem Giỏ Hàng thay vì bắt người dùng phải nhập ID bằng tay.

---

## 💻 Hướng Dẫn Cài Đặt và Chạy (How to Run)

Dự án yêu cầu bắt buộc phải cài đặt **Docker** và **Docker Compose**.

1. **Clone mã nguồn:**
   ```bash
   git clone <repo_url>
   cd bookstore-microservice
   ```

2. **Dựng và Khởi động cấu trúc Server:**
   Hệ thống sẽ kéo Image `python:3.11-slim`, tự động cài đặt các modules (Django, djangorestframework, requests) ở từng container thông qua file `Dockerfile`:
   ```bash
   docker compose up --build -d
   ```
   *Quá trình này có thể tốn 1-3 phút tuỳ tốc độ mạng của bạn.*

3. **Chạy Migrate Khởi tạo Database SQLite cho từng Service:**
   Bởi vì mỗi dịch vụ dùng 1 DB độc lập, bạn sẽ cần Migrate cho toàn bộ. Hệ thống sẽ tự tạo các file `db.sqlite3` vào volume cục bộ. Có thể dùng lệnh nhanh cộp mác (chỉ cần chạy lần đầu tiên):
   ```bash
   docker compose exec api-gateway python manage.py migrate
   docker compose exec book-service python manage.py migrate
   docker compose exec customer-service python manage.py migrate
   docker compose exec cart-service python manage.py migrate
   docker compose exec order-service python manage.py migrate
   docker compose exec pay-service python manage.py migrate
   docker compose exec ship-service python manage.py migrate
   docker compose exec comment-rate-service python manage.py migrate
   docker compose exec recommender-ai-service python manage.py migrate
   ```

4. **Trải nghiệm Hệ thống:**
   - Mở File cấu hình Browser Web Interface: **http://localhost:8000/**
   - Chạy test API bằng dòng lệnh cURL (tuỳ chọn) có cung cấp sẵn kịch bản.

## 👥 Tác giả
- Author: Nguyễn Tùng Dương
- MSSV: B22DCVT114
- Môn học: Kiến trúc & Thiết kế phần mềm (PTIT)
- Tài liệu học vụ Assignment 5.
