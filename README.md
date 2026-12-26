
# Xây dựng mô hình cân bằng tải cho hệ thống máy chủ Web sử dụng Nginx

## 1. Giới thiệu

Đây là đồ án cơ sở ngành xây dựng mô hình cân bằng tải cho hệ thống máy chủ Web sử dụng Nginx và.

Hệ thống gồm một Nginx Load Balancer và hai Web Server. Nginx tiếp nhận yêu cầu từ người dùng và phân phối đến các Web Server. Chương trình Python thực hiện giám sát tài nguyên, đánh giá mức tải và tự động điều chỉnh trọng số phân phối yêu cầu.

Ngoài ra, hệ thống sử dụng Flask và Socket.IO để xây dựng Dashboard, giúp theo dõi trạng thái và thông tin tài nguyên của các máy chủ.

## 2. Công nghệ sử dụng

- **Nginx:** Tiếp nhận và phân phối yêu cầu HTTP.
- **Docker:** Triển khai các máy chủ dưới dạng container.
- **Docker Compose:** Quản lý và khởi chạy các dịch vụ.
- **Python:** Giám sát tài nguyên và điều chỉnh trọng số.
- **Docker SDK for Python:** Thu thập thông tin từ các container.
- **Flask:** Xây dựng giao diện Dashboard.
- **Socket.IO:** Truyền dữ liệu và cập nhật thông tin trên Dashboard.

## 3. Các chức năng chính

- Phân phối yêu cầu HTTP bằng thuật toán Round Robin.
- Giám sát trạng thái hoạt động và mức sử dụng CPU, RAM của hai Web Server.
- Tính điểm tải dựa trên thông số CPU và RAM.
- Tự động điều chỉnh trọng số theo thuật toán Weighted Round Robin.
- Phát hiện Web Server dừng hoạt động và cập nhật cấu hình Nginx.
- Hiển thị thông tin giám sát trên Dashboard.
- Tự động cập nhật dữ liệu trên giao diện mà không cần tải lại trang.

## 4. Yêu cầu môi trường

- Docker Desktop.
- Docker Compose.
- Python.
- Các thư viện Python cần thiết:
  - docker
  - flask
  - flask-socketio
  - simple-websocket

## 5. Hướng dẫn chạy chương trình

### Bước 1: Khởi chạy các container

Mở Terminal tại thư mục dự án và chạy lệnh:

```powershell
docker compose up -d
```

Kiểm tra trạng thái các container:

```powershell
docker compose ps
```

### Bước 2: Chạy chương trình điều khiển tự động

Mở một Terminal khác và chạy:

```powershell
py .\monitor\auto_controller.py
```

Chương trình sẽ giám sát tài nguyên và tự động điều chỉnh trọng số của các Web Server.

### Bước 3: Khởi chạy Dashboard

Mở thêm một Terminal khác và chạy:

```powershell
py .\monitor\dashboard.py
```

Sau đó truy cập Dashboard tại địa chỉ:

[http://localhost:5000](http://localhost:5000)

### Bước 4: Truy cập hệ thống Web

Mở trình duyệt và truy cập:

[http://localhost:8080](http://localhost:8080)

Nginx sẽ tiếp nhận yêu cầu và phân phối đến các Web Server theo cấu hình hiện tại.

## 6. Kiểm tra và dừng hệ thống

Kiểm tra thông tin giám sát:

```powershell
py .\monitor\monitor.py
```

Xem nhật ký hoạt động của Nginx:

```powershell
docker compose logs --tail=20 nginx-lb
```

Dừng các container:

```powershell
docker compose down
```

