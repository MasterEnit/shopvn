# ShopVN - Trang Web Bán Hàng

Trang web thương mại điện tử được xây dựng bằng Flask, tích hợp cổng thanh toán **Ngân Lượng** (NganLuong.vn).

## Tính năng

- **Trang chủ** với sản phẩm nổi bật, giảm giá
- **Danh mục sản phẩm** - lọc, tìm kiếm, sắp xếp
- **Chi tiết sản phẩm** - mô tả, giá, tồn kho
- **Giỏ hàng** - thêm, sửa, xóa sản phẩm (AJAX)
- **Đăng ký / Đăng nhập** người dùng
- **Thanh toán** qua Ngân Lượng (ATM, Internet Banking, Visa, Ví NL)
- **Quản lý đơn hàng** cho khách hàng
- **Admin Panel** - quản lý sản phẩm, danh mục, đơn hàng

## Cài đặt

### 1. Tạo môi trường ảo

```bash
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
```

### 2. Cài đặt dependencies

```bash
pip install -r requirements.txt
```

### 3. Cấu hình

Copy file `.env.example` thành `.env` và cập nhật thông tin:

```bash
cp .env.example .env
```

Cập nhật thông tin Ngân Lượng trong file `.env`:
- `NGANLUONG_MERCHANT_ID` - Mã merchant từ Ngân Lượng
- `NGANLUONG_MERCHANT_PASSWORD` - Mật khẩu merchant
- `NGANLUONG_RECEIVER_EMAIL` - Email nhận tiền

### 4. Tạo dữ liệu mẫu

```bash
python seed.py
```

### 5. Chạy ứng dụng

```bash
python app.py
```

Truy cập: http://localhost:5000

## Tài khoản mặc định

| Vai trò | Username | Password |
|---------|----------|----------|
| Admin   | admin    | admin123 |

## Cấu trúc dự án

```
banhang/
├── app.py              # Ứng dụng chính & routes
├── config.py           # Cấu hình
├── models.py           # Database models
├── forms.py            # WTForms
├── nganluong.py        # Tích hợp Ngân Lượng API
├── seed.py             # Dữ liệu mẫu
├── requirements.txt    # Dependencies
├── .env.example        # Mẫu cấu hình
├── static/
│   ├── css/style.css   # Styles
│   ├── js/main.js      # JavaScript
│   └── images/         # Hình ảnh sản phẩm
└── templates/
    ├── base.html       # Template gốc
    ├── index.html      # Trang chủ
    ├── products.html   # Danh sách SP
    ├── product_detail.html
    ├── cart.html       # Giỏ hàng
    ├── checkout.html   # Thanh toán
    ├── login.html      # Đăng nhập
    ├── register.html   # Đăng ký
    ├── orders.html     # Đơn hàng
    └── admin/          # Admin panel
```

## Thanh toán Ngân Lượng

### Đăng ký tài khoản

1. Đăng ký tại [nganluong.vn](https://www.nganluong.vn)
2. Đăng ký merchant và lấy thông tin API
3. Dùng sandbox để test: [sandbox.nganluong.vn](https://sandbox.nganluong.vn)

### Quy trình thanh toán

1. Khách chọn sản phẩm → Thêm vào giỏ hàng
2. Nhập thông tin giao hàng → Chọn phương thức thanh toán
3. Chuyển hướng sang Ngân Lượng để thanh toán
4. Ngân Lượng xử lý → Redirect về kết quả
5. IPN callback tự động cập nhật trạng thái

### Phương thức hỗ trợ

- **ATM nội địa** - Vietcombank, BIDV, Techcombank...
- **Internet Banking** - BIDV, Vietinbank, ACB...
- **Thẻ quốc tế** - Visa, Mastercard
- **Ví Ngân Lượng**

## Deploy lên Internet

### Cách 1: Render.com (Miễn phí, dễ nhất)

> Render cung cấp free tier cho web service + PostgreSQL database.

**Bước 1**: Push code lên GitHub

```bash
git init
git add .
git commit -m "Initial commit - ShopVN e-commerce"
gh repo create shopvn --public --push --source=.
```

**Bước 2**: Deploy trên Render

1. Đăng ký tại [render.com](https://render.com) (đăng nhập bằng GitHub)
2. Vào Dashboard → **New** → **Blueprint**
3. Kết nối repo GitHub vừa tạo
4. Render sẽ tự đọc file `render.yaml` và tạo:
   - Web Service (Python)
   - PostgreSQL Database
5. Thêm biến môi trường Ngân Lượng trong tab **Environment**:
   - `NGANLUONG_MERCHANT_ID`
   - `NGANLUONG_MERCHANT_PASSWORD`
   - `NGANLUONG_RECEIVER_EMAIL`
   - `NGANLUONG_URL` (dùng URL production khi go-live)
6. Chờ deploy xong → truy cập URL `https://shopvn.onrender.com`

**Bước 3**: Tạo dữ liệu mẫu (tùy chọn)

Vào tab **Shell** trên Render, chạy:
```bash
python seed.py
```

---

### Cách 2: Railway.app (Đơn giản)

1. Đăng ký tại [railway.app](https://railway.app)
2. **New Project** → **Deploy from GitHub Repo**
3. Thêm PostgreSQL: **New** → **Database** → **PostgreSQL**
4. Railway tự detect `Procfile` và deploy
5. Thêm biến môi trường: `SECRET_KEY`, `NGANLUONG_*`
6. Railway tự cung cấp `DATABASE_URL`

---

### Cách 3: VPS + Docker (Linh hoạt nhất)

Phù hợp khi bạn có VPS (DigitalOcean, Vultr, AWS EC2...).

**Bước 1**: SSH vào server, cài Docker

```bash
sudo apt update && sudo apt install -y docker.io docker-compose-v2
```

**Bước 2**: Tạo `docker-compose.yml` trên server

```yaml
services:
  web:
    build: .
    ports:
      - "80:8000"
    environment:
      - SECRET_KEY=your-secret-key-here
      - DATABASE_URL=postgresql://shopvn:password@db:5432/shopvn
      - NGANLUONG_MERCHANT_ID=your-merchant-id
      - NGANLUONG_MERCHANT_PASSWORD=your-password
      - NGANLUONG_RECEIVER_EMAIL=your-email@example.com
    depends_on:
      - db
    restart: always

  db:
    image: postgres:16-alpine
    environment:
      - POSTGRES_DB=shopvn
      - POSTGRES_USER=shopvn
      - POSTGRES_PASSWORD=password
    volumes:
      - pgdata:/var/lib/postgresql/data
    restart: always

volumes:
  pgdata:
```

**Bước 3**: Deploy

```bash
git clone https://github.com/your-username/shopvn.git
cd shopvn
docker compose up -d --build
docker compose exec web python seed.py
```

**Bước 4**: Cấu hình domain + SSL

```bash
sudo apt install -y nginx certbot python3-certbot-nginx

# Tạo nginx config trỏ domain về localhost:80
# Chạy certbot để lấy SSL miễn phí (Let's Encrypt)
sudo certbot --nginx -d yourdomain.com
```

---

### So sánh các lựa chọn

| Tiêu chí | Render | Railway | VPS + Docker |
|----------|--------|---------|-------------|
| Chi phí | Miễn phí (có giới hạn) | $5/tháng | Từ $4-6/tháng |
| Độ khó | Rất dễ | Dễ | Trung bình |
| SSL/HTTPS | Tự động | Tự động | Cần cấu hình |
| Custom domain | Có | Có | Có |
| Database | PostgreSQL miễn phí | PostgreSQL | Tự quản lý |
| Uptime | Sleep sau 15 phút (free) | Luôn chạy | Luôn chạy |
| Phù hợp | Demo, dự án nhỏ | Startup | Production lớn |

> **Lưu ý quan trọng**: Để Ngân Lượng hoạt động, website **phải có HTTPS** và **domain công khai** để nhận IPN callback.

## Tech Stack

- **Backend**: Python Flask + Gunicorn
- **Database**: SQLite (dev) / PostgreSQL (production)
- **Frontend**: Bootstrap 5, Bootstrap Icons
- **Authentication**: Flask-Login
- **Forms**: Flask-WTF / WTForms
- **Payment**: Ngân Lượng API v3.2
- **Deploy**: Docker, Render, Railway
