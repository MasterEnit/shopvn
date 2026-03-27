import os
import uuid
import re
from datetime import datetime
from functools import wraps

from flask import (Flask, render_template, request, redirect, url_for,
                   flash, session, jsonify, abort)
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_wtf.csrf import CSRFProtect
from werkzeug.utils import secure_filename

from config import Config
from models import db, User, Product, Category, Order, OrderItem
from forms import (LoginForm, RegisterForm, CheckoutForm, ProductForm, CategoryForm)
from nganluong import NganLuong, BANK_LIST


app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
csrf = CSRFProtect(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Vui lòng đăng nhập để tiếp tục.'

nganluong = NganLuong()
nganluong.init_app(app)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return decorated_function


def slugify(text):
    text = text.lower().strip()
    text = re.sub(r'[àáạảãâầấậẩẫăằắặẳẵ]', 'a', text)
    text = re.sub(r'[èéẹẻẽêềếệểễ]', 'e', text)
    text = re.sub(r'[ìíịỉĩ]', 'i', text)
    text = re.sub(r'[òóọỏõôồốộổỗơờớợởỡ]', 'o', text)
    text = re.sub(r'[ùúụủũưừứựửữ]', 'u', text)
    text = re.sub(r'[ỳýỵỷỹ]', 'y', text)
    text = re.sub(r'[đ]', 'd', text)
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[-\s]+', '-', text)
    return text.strip('-')


def get_cart():
    return session.get('cart', {})


def save_cart(cart):
    session['cart'] = cart


def format_currency(value):
    try:
        return f"{int(value):,.0f}".replace(",", ".") + "đ"
    except (ValueError, TypeError):
        return "0đ"


app.jinja_env.filters['currency'] = format_currency


# ==================== PUBLIC ROUTES ====================

@app.route('/')
def index():
    featured_products = Product.query.filter_by(is_active=True).order_by(
        Product.created_at.desc()).limit(8).all()
    sale_products = Product.query.filter(
        Product.is_active == True,
        Product.sale_price.isnot(None),
        Product.sale_price < Product.price
    ).limit(4).all()
    categories = Category.query.all()
    return render_template('index.html', products=featured_products,
                           sale_products=sale_products, categories=categories)


@app.route('/san-pham')
def products():
    page = request.args.get('page', 1, type=int)
    category_slug = request.args.get('danh-muc')
    search = request.args.get('q', '').strip()
    sort = request.args.get('sort', 'newest')

    query = Product.query.filter_by(is_active=True)

    if category_slug:
        cat = Category.query.filter_by(slug=category_slug).first()
        if cat:
            query = query.filter_by(category_id=cat.id)

    if search:
        query = query.filter(Product.name.ilike(f'%{search}%'))

    if sort == 'price_asc':
        query = query.order_by(Product.price.asc())
    elif sort == 'price_desc':
        query = query.order_by(Product.price.desc())
    else:
        query = query.order_by(Product.created_at.desc())

    pagination = query.paginate(page=page, per_page=12, error_out=False)
    categories = Category.query.all()
    return render_template('products.html', pagination=pagination,
                           categories=categories, current_category=category_slug,
                           search=search, sort=sort)


@app.route('/san-pham/<slug>')
def product_detail(slug):
    product = Product.query.filter_by(slug=slug, is_active=True).first_or_404()
    related = Product.query.filter(
        Product.category_id == product.category_id,
        Product.id != product.id,
        Product.is_active == True
    ).limit(4).all()
    return render_template('product_detail.html', product=product, related=related)


# ==================== CART ROUTES ====================

@app.route('/gio-hang')
def cart():
    cart_data = get_cart()
    items = []
    total = 0
    for product_id, qty in cart_data.items():
        product = db.session.get(Product, int(product_id))
        if product:
            subtotal = product.current_price * qty
            items.append({'product': product, 'quantity': qty, 'subtotal': subtotal})
            total += subtotal
    return render_template('cart.html', items=items, total=total)


@app.route('/gio-hang/them', methods=['POST'])
def add_to_cart():
    product_id = request.form.get('product_id', type=int)
    quantity = request.form.get('quantity', 1, type=int)

    product = db.session.get(Product, product_id)
    if not product or not product.is_active:
        flash('Sản phẩm không tồn tại.', 'error')
        return redirect(url_for('index'))

    if quantity < 1:
        quantity = 1
    if quantity > product.stock:
        flash(f'Chỉ còn {product.stock} sản phẩm trong kho.', 'warning')
        quantity = product.stock

    cart_data = get_cart()
    pid = str(product_id)
    cart_data[pid] = cart_data.get(pid, 0) + quantity
    if cart_data[pid] > product.stock:
        cart_data[pid] = product.stock

    save_cart(cart_data)
    flash(f'Đã thêm "{product.name}" vào giỏ hàng!', 'success')

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({'success': True, 'cart_count': sum(cart_data.values())})
    return redirect(url_for('cart'))


@app.route('/gio-hang/cap-nhat', methods=['POST'])
def update_cart():
    product_id = request.form.get('product_id')
    quantity = request.form.get('quantity', 0, type=int)

    cart_data = get_cart()
    if quantity <= 0:
        cart_data.pop(str(product_id), None)
    else:
        product = db.session.get(Product, int(product_id))
        if product and quantity <= product.stock:
            cart_data[str(product_id)] = quantity
    save_cart(cart_data)
    return redirect(url_for('cart'))


@app.route('/gio-hang/xoa/<int:product_id>')
def remove_from_cart(product_id):
    cart_data = get_cart()
    cart_data.pop(str(product_id), None)
    save_cart(cart_data)
    flash('Đã xóa sản phẩm khỏi giỏ hàng.', 'info')
    return redirect(url_for('cart'))


@app.route('/cart-count')
def cart_count():
    cart_data = get_cart()
    return jsonify({'count': sum(cart_data.values())})


# ==================== AUTH ROUTES ====================

@app.route('/dang-nhap', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash('Đăng nhập thành công!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page if next_page else url_for('index'))
        flash('Tên đăng nhập hoặc mật khẩu không đúng.', 'error')
    return render_template('login.html', form=form)


@app.route('/dang-ky', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = RegisterForm()
    if form.validate_on_submit():
        if User.query.filter_by(username=form.username.data).first():
            flash('Tên đăng nhập đã tồn tại.', 'error')
            return render_template('register.html', form=form)
        if User.query.filter_by(email=form.email.data).first():
            flash('Email đã được sử dụng.', 'error')
            return render_template('register.html', form=form)
        user = User(
            username=form.username.data,
            email=form.email.data,
            full_name=form.full_name.data,
            phone=form.phone.data
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        login_user(user)
        flash('Đăng ký thành công!', 'success')
        return redirect(url_for('index'))
    return render_template('register.html', form=form)


@app.route('/dang-xuat')
@login_required
def logout():
    logout_user()
    flash('Đã đăng xuất.', 'info')
    return redirect(url_for('index'))


# ==================== CHECKOUT & PAYMENT ====================

@app.route('/thanh-toan', methods=['GET', 'POST'])
@login_required
def checkout():
    cart_data = get_cart()
    if not cart_data:
        flash('Giỏ hàng trống.', 'warning')
        return redirect(url_for('cart'))

    items = []
    total = 0
    for product_id, qty in cart_data.items():
        product = db.session.get(Product, int(product_id))
        if product and product.is_active:
            subtotal = product.current_price * qty
            items.append({'product': product, 'quantity': qty, 'subtotal': subtotal})
            total += subtotal

    if not items:
        flash('Giỏ hàng trống.', 'warning')
        return redirect(url_for('cart'))

    form = CheckoutForm()
    if request.method == 'GET':
        form.full_name.data = current_user.full_name
        form.email.data = current_user.email
        form.phone.data = current_user.phone
        form.address.data = current_user.address

    if form.validate_on_submit():
        order_code = f"DH{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:6].upper()}"

        order = Order(
            order_code=order_code,
            user_id=current_user.id,
            full_name=form.full_name.data,
            email=form.email.data,
            phone=form.phone.data,
            address=form.address.data,
            note=form.note.data,
            total_amount=total,
            payment_method=form.payment_method.data,
        )
        db.session.add(order)
        db.session.flush()

        for item in items:
            order_item = OrderItem(
                order_id=order.id,
                product_id=item['product'].id,
                product_name=item['product'].name,
                quantity=item['quantity'],
                price=item['product'].current_price,
            )
            db.session.add(order_item)
            item['product'].stock -= item['quantity']

        db.session.commit()

        result = nganluong.create_payment_url(
            order_code=order_code,
            total_amount=total,
            buyer_name=form.full_name.data,
            buyer_email=form.email.data,
            buyer_phone=form.phone.data,
            order_description=f'Thanh toán đơn hàng {order_code}',
            payment_method=form.payment_method.data,
            bank_code=form.bank_code.data or '',
        )

        if result.get('error_code') == '00' and result.get('checkout_url'):
            session.pop('cart', None)
            return redirect(result['checkout_url'])
        else:
            order.payment_status = 'pending'
            db.session.commit()
            session.pop('cart', None)
            flash(
                f'Đơn hàng {order_code} đã được tạo. '
                f'Thanh toán qua Ngân Lượng tạm thời chưa khả dụng (sandbox). '
                f'Vui lòng cấu hình thông tin merchant trong file .env.',
                'warning'
            )
            return redirect(url_for('order_detail', order_code=order_code))

    return render_template('checkout.html', form=form, items=items,
                           total=total, bank_list=BANK_LIST)


@app.route('/thanh-toan/ket-qua')
def payment_return():
    token = request.args.get('token', '')
    if not token:
        flash('Không tìm thấy thông tin thanh toán.', 'error')
        return redirect(url_for('index'))

    result = nganluong.verify_payment(token)
    order_code = result.get('order_code', '')
    order = Order.query.filter_by(order_code=order_code).first()

    if order and result.get('transaction_status') == '00':
        order.payment_status = 'paid'
        order.transaction_id = result.get('transaction_id', '')
        order.order_status = 'confirmed'
        db.session.commit()
        flash('Thanh toán thành công!', 'success')
    elif order:
        order.payment_status = 'failed'
        db.session.commit()
        flash('Thanh toán không thành công. Vui lòng thử lại.', 'error')

    return render_template('payment_result.html', order=order, result=result)


@app.route('/thanh-toan/huy')
def payment_cancel():
    flash('Bạn đã hủy thanh toán.', 'warning')
    return redirect(url_for('cart'))


@app.route('/thanh-toan/notify', methods=['POST'])
@csrf.exempt
def payment_notify():
    """IPN callback from Ngân Lượng."""
    token = request.form.get('token', '')
    if token:
        result = nganluong.verify_payment(token)
        order_code = result.get('order_code', '')
        order = Order.query.filter_by(order_code=order_code).first()
        if order and result.get('transaction_status') == '00':
            order.payment_status = 'paid'
            order.transaction_id = result.get('transaction_id', '')
            order.order_status = 'confirmed'
            db.session.commit()
    return 'OK', 200


# ==================== USER ORDERS ====================

@app.route('/don-hang')
@login_required
def orders():
    user_orders = Order.query.filter_by(user_id=current_user.id).order_by(
        Order.created_at.desc()).all()
    return render_template('orders.html', orders=user_orders)


@app.route('/don-hang/<order_code>')
@login_required
def order_detail(order_code):
    order = Order.query.filter_by(order_code=order_code, user_id=current_user.id).first_or_404()
    return render_template('order_detail.html', order=order)


# ==================== ADMIN ROUTES ====================

@app.route('/admin')
@login_required
@admin_required
def admin_dashboard():
    total_orders = Order.query.count()
    total_revenue = db.session.query(db.func.sum(Order.total_amount)).filter_by(
        payment_status='paid').scalar() or 0
    total_products = Product.query.count()
    total_users = User.query.count()
    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(10).all()
    return render_template('admin/dashboard.html',
                           total_orders=total_orders, total_revenue=total_revenue,
                           total_products=total_products, total_users=total_users,
                           recent_orders=recent_orders)


@app.route('/admin/san-pham')
@login_required
@admin_required
def admin_products():
    page = request.args.get('page', 1, type=int)
    products = Product.query.order_by(Product.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False)
    return render_template('admin/products.html', pagination=products)


@app.route('/admin/san-pham/them', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_add_product():
    form = ProductForm()
    form.category_id.choices = [(c.id, c.name) for c in Category.query.all()]
    if form.validate_on_submit():
        product = Product(
            name=form.name.data,
            slug=slugify(form.name.data),
            description=form.description.data,
            price=form.price.data,
            sale_price=form.sale_price.data,
            stock=form.stock.data,
            category_id=form.category_id.data,
            is_active=form.is_active.data,
        )
        if form.image.data:
            file = form.image.data
            if hasattr(file, 'filename') and file.filename:
                filename = secure_filename(f"{uuid.uuid4().hex}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                product.image = filename
        db.session.add(product)
        db.session.commit()
        flash('Thêm sản phẩm thành công!', 'success')
        return redirect(url_for('admin_products'))
    return render_template('admin/product_form.html', form=form, title='Thêm sản phẩm')


@app.route('/admin/san-pham/sua/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_edit_product(id):
    product = db.session.get(Product, id) or abort(404)
    form = ProductForm(obj=product)
    form.category_id.choices = [(c.id, c.name) for c in Category.query.all()]
    if form.validate_on_submit():
        product.name = form.name.data
        product.slug = slugify(form.name.data)
        product.description = form.description.data
        product.price = form.price.data
        product.sale_price = form.sale_price.data
        product.stock = form.stock.data
        product.category_id = form.category_id.data
        product.is_active = form.is_active.data
        if form.image.data:
            file = form.image.data
            if hasattr(file, 'filename') and file.filename:
                filename = secure_filename(f"{uuid.uuid4().hex}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                product.image = filename
        db.session.commit()
        flash('Cập nhật sản phẩm thành công!', 'success')
        return redirect(url_for('admin_products'))
    return render_template('admin/product_form.html', form=form,
                           title='Sửa sản phẩm', product=product)


@app.route('/admin/san-pham/xoa/<int:id>', methods=['POST'])
@login_required
@admin_required
def admin_delete_product(id):
    product = db.session.get(Product, id) or abort(404)
    db.session.delete(product)
    db.session.commit()
    flash('Đã xóa sản phẩm.', 'info')
    return redirect(url_for('admin_products'))


@app.route('/admin/danh-muc', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_categories():
    form = CategoryForm()
    if form.validate_on_submit():
        cat = Category(name=form.name.data, slug=slugify(form.name.data),
                       description=form.description.data)
        db.session.add(cat)
        db.session.commit()
        flash('Thêm danh mục thành công!', 'success')
        return redirect(url_for('admin_categories'))
    categories = Category.query.all()
    return render_template('admin/categories.html', form=form, categories=categories)


@app.route('/admin/danh-muc/xoa/<int:id>', methods=['POST'])
@login_required
@admin_required
def admin_delete_category(id):
    cat = db.session.get(Category, id) or abort(404)
    db.session.delete(cat)
    db.session.commit()
    flash('Đã xóa danh mục.', 'info')
    return redirect(url_for('admin_categories'))


@app.route('/admin/don-hang')
@login_required
@admin_required
def admin_orders():
    page = request.args.get('page', 1, type=int)
    status = request.args.get('status', '')
    query = Order.query
    if status:
        query = query.filter_by(order_status=status)
    orders = query.order_by(Order.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False)
    return render_template('admin/orders.html', pagination=orders, current_status=status)


@app.route('/admin/don-hang/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_order_detail(id):
    order = db.session.get(Order, id) or abort(404)
    if request.method == 'POST':
        new_status = request.form.get('order_status')
        if new_status in ('pending', 'confirmed', 'shipping', 'delivered', 'cancelled'):
            order.order_status = new_status
            db.session.commit()
            flash('Cập nhật trạng thái đơn hàng thành công!', 'success')
    return render_template('admin/order_detail.html', order=order)


# ==================== CONTEXT PROCESSOR ====================

@app.context_processor
def inject_cart_count():
    cart_data = get_cart()
    return {'cart_count': sum(cart_data.values())}


@app.context_processor
def inject_categories():
    return {'all_categories': Category.query.all()}


# ==================== INIT DB ====================

def init_db():
    with app.app_context():
        db.create_all()
        if not User.query.filter_by(username='admin').first():
            admin = User(
                username='admin',
                email='admin@example.com',
                full_name='Quản trị viên',
                is_admin=True
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()


if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
