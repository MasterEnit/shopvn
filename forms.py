from flask_wtf import FlaskForm
from wtforms import (StringField, PasswordField, TextAreaField, FloatField,
                     IntegerField, SelectField, BooleanField, FileField)
from wtforms.validators import DataRequired, Email, Length, EqualTo, Optional, NumberRange


class LoginForm(FlaskForm):
    username = StringField('Tên đăng nhập', validators=[DataRequired()])
    password = PasswordField('Mật khẩu', validators=[DataRequired()])


class RegisterForm(FlaskForm):
    username = StringField('Tên đăng nhập', validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    full_name = StringField('Họ và tên', validators=[DataRequired(), Length(max=150)])
    phone = StringField('Số điện thoại', validators=[Optional(), Length(max=20)])
    password = PasswordField('Mật khẩu', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Xác nhận mật khẩu', validators=[
        DataRequired(), EqualTo('password', message='Mật khẩu không khớp')
    ])


class CheckoutForm(FlaskForm):
    full_name = StringField('Họ và tên', validators=[DataRequired(), Length(max=150)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    phone = StringField('Số điện thoại', validators=[DataRequired(), Length(max=20)])
    address = TextAreaField('Địa chỉ giao hàng', validators=[DataRequired()])
    note = TextAreaField('Ghi chú', validators=[Optional()])
    payment_method = SelectField('Phương thức thanh toán', choices=[
        ('ATM_ONLINE', 'Thẻ ATM nội địa'),
        ('IB_ONLINE', 'Internet Banking'),
        ('VISA', 'Thẻ Visa/Mastercard'),
        ('NL', 'Ví Ngân Lượng'),
    ])
    bank_code = SelectField('Ngân hàng', choices=[], validators=[Optional()])


class ProductForm(FlaskForm):
    name = StringField('Tên sản phẩm', validators=[DataRequired(), Length(max=200)])
    description = TextAreaField('Mô tả', validators=[Optional()])
    price = FloatField('Giá (VNĐ)', validators=[DataRequired(), NumberRange(min=0)])
    sale_price = FloatField('Giá khuyến mãi (VNĐ)', validators=[Optional(), NumberRange(min=0)])
    stock = IntegerField('Tồn kho', validators=[DataRequired(), NumberRange(min=0)])
    category_id = SelectField('Danh mục', coerce=int)
    is_active = BooleanField('Đang bán', default=True)
    image = FileField('Hình ảnh')


class CategoryForm(FlaskForm):
    name = StringField('Tên danh mục', validators=[DataRequired(), Length(max=100)])
    description = TextAreaField('Mô tả', validators=[Optional()])
