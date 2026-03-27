"""Tạo dữ liệu mẫu cho trang web bán hàng."""

from app import app, db, init_db, slugify
from models import User, Category, Product


def seed():
    init_db()

    with app.app_context():
        if Product.query.count() > 0:
            print("Dữ liệu đã tồn tại. Bỏ qua seed.")
            return

        categories = [
            Category(name='Điện thoại', slug='dien-thoai', description='Smartphone các hãng'),
            Category(name='Laptop', slug='laptop', description='Máy tính xách tay'),
            Category(name='Phụ kiện', slug='phu-kien', description='Phụ kiện công nghệ'),
            Category(name='Đồng hồ', slug='dong-ho', description='Đồng hồ thông minh'),
            Category(name='Âm thanh', slug='am-thanh', description='Tai nghe, loa'),
            Category(name='Máy tính bảng', slug='may-tinh-bang', description='Tablet các loại'),
        ]
        db.session.add_all(categories)
        db.session.flush()

        products = [
            Product(name='iPhone 15 Pro Max 256GB', slug='iphone-15-pro-max-256gb',
                    description='iPhone 15 Pro Max với chip A17 Pro, camera 48MP, màn hình Super Retina XDR 6.7 inch. Thiết kế titanium sang trọng.',
                    price=34990000, stock=25, category_id=categories[0].id, is_active=True),
            Product(name='Samsung Galaxy S24 Ultra', slug='samsung-galaxy-s24-ultra',
                    description='Galaxy S24 Ultra với Galaxy AI, camera 200MP, S Pen tích hợp, Snapdragon 8 Gen 3.',
                    price=31990000, sale_price=29990000, stock=30, category_id=categories[0].id, is_active=True),
            Product(name='Xiaomi 14 Ultra', slug='xiaomi-14-ultra',
                    description='Xiaomi 14 Ultra với camera Leica, Snapdragon 8 Gen 3, sạc nhanh 90W.',
                    price=23990000, sale_price=21990000, stock=20, category_id=categories[0].id, is_active=True),
            Product(name='OPPO Find X7 Ultra', slug='oppo-find-x7-ultra',
                    description='OPPO Find X7 Ultra với 4 camera Hasselblad, pin 5400mAh, sạc nhanh 100W.',
                    price=22990000, stock=15, category_id=categories[0].id, is_active=True),

            Product(name='MacBook Pro 14 M3 Pro', slug='macbook-pro-14-m3-pro',
                    description='MacBook Pro 14 inch với chip M3 Pro, 18GB RAM, 512GB SSD. Hiệu năng vượt trội cho công việc sáng tạo.',
                    price=49990000, stock=10, category_id=categories[1].id, is_active=True),
            Product(name='Dell XPS 15 2024', slug='dell-xps-15-2024',
                    description='Dell XPS 15 với Intel Core Ultra 7, 16GB RAM, màn hình OLED 3.5K. Mỏng nhẹ, sang trọng.',
                    price=42990000, sale_price=39990000, stock=8, category_id=categories[1].id, is_active=True),
            Product(name='ASUS ROG Zephyrus G16', slug='asus-rog-zephyrus-g16',
                    description='Laptop gaming ASUS ROG với RTX 4070, Intel Core i9, màn hình 240Hz.',
                    price=45990000, stock=5, category_id=categories[1].id, is_active=True),
            Product(name='Lenovo ThinkPad X1 Carbon Gen 12', slug='lenovo-thinkpad-x1-carbon-gen-12',
                    description='ThinkPad X1 Carbon Gen 12 - Laptop doanh nhân cao cấp, nhẹ 1.08kg.',
                    price=38990000, sale_price=35990000, stock=12, category_id=categories[1].id, is_active=True),

            Product(name='Cáp sạc USB-C 100W Anker', slug='cap-sac-usb-c-100w-anker',
                    description='Cáp sạc nhanh USB-C 100W, dài 1.8m, vỏ nylon bền bỉ.',
                    price=350000, sale_price=280000, stock=100, category_id=categories[2].id, is_active=True),
            Product(name='Ốp lưng iPhone 15 MagSafe', slug='op-lung-iphone-15-magsafe',
                    description='Ốp lưng trong suốt MagSafe cho iPhone 15 series, chống sốc.',
                    price=450000, stock=80, category_id=categories[2].id, is_active=True),
            Product(name='Sạc nhanh GaN 65W Ugreen', slug='sac-nhanh-gan-65w-ugreen',
                    description='Củ sạc nhanh GaN 65W, 3 cổng (2 USB-C + 1 USB-A), nhỏ gọn.',
                    price=650000, sale_price=550000, stock=60, category_id=categories[2].id, is_active=True),

            Product(name='Apple Watch Series 9', slug='apple-watch-series-9',
                    description='Apple Watch Series 9 với chip S9, Double Tap, màn hình sáng hơn.',
                    price=11990000, stock=20, category_id=categories[3].id, is_active=True),
            Product(name='Samsung Galaxy Watch 6 Classic', slug='samsung-galaxy-watch-6-classic',
                    description='Galaxy Watch 6 Classic với vòng bezel xoay, đo huyết áp, theo dõi giấc ngủ.',
                    price=8990000, sale_price=7490000, stock=15, category_id=categories[3].id, is_active=True),

            Product(name='AirPods Pro 2 USB-C', slug='airpods-pro-2-usb-c',
                    description='AirPods Pro 2 với cổng USB-C, chống ồn chủ động, Adaptive Audio.',
                    price=6790000, stock=35, category_id=categories[4].id, is_active=True),
            Product(name='Sony WH-1000XM5', slug='sony-wh-1000xm5',
                    description='Tai nghe chụp tai Sony WH-1000XM5, chống ồn số 1 thế giới, pin 30 giờ.',
                    price=8490000, sale_price=7290000, stock=18, category_id=categories[4].id, is_active=True),
            Product(name='JBL Flip 6', slug='jbl-flip-6',
                    description='Loa bluetooth JBL Flip 6, chống nước IP67, pin 12 giờ, âm bass mạnh mẽ.',
                    price=2790000, stock=40, category_id=categories[4].id, is_active=True),

            Product(name='iPad Air M2 11 inch', slug='ipad-air-m2-11-inch',
                    description='iPad Air M2 11 inch, 128GB, hỗ trợ Apple Pencil Pro.',
                    price=16990000, stock=10, category_id=categories[5].id, is_active=True),
            Product(name='Samsung Galaxy Tab S9 FE', slug='samsung-galaxy-tab-s9-fe',
                    description='Galaxy Tab S9 FE với bút S Pen, chống nước IP68, pin 8000mAh.',
                    price=10990000, sale_price=9490000, stock=12, category_id=categories[5].id, is_active=True),
        ]

        db.session.add_all(products)
        db.session.commit()
        print(f"Đã tạo {len(categories)} danh mục và {len(products)} sản phẩm mẫu.")
        print("Tài khoản admin: admin / admin123")


if __name__ == '__main__':
    seed()
