"""
Tích hợp cổng thanh toán Ngân Lượng (NganLuong.vn)
API Version 3.5 - Seamless Checkout
Docs: https://developer.nganluong.vn
"""

import hashlib
import requests
from flask import current_app, url_for


class NganLuong:
    VERSION = '3.2'

    def __init__(self, app=None):
        self.merchant_id = ''
        self.merchant_password = ''
        self.receiver_email = ''
        self.api_url = ''
        if app:
            self.init_app(app)

    def init_app(self, app):
        self.merchant_id = app.config['NGANLUONG_MERCHANT_ID']
        self.merchant_password = app.config['NGANLUONG_MERCHANT_PASSWORD']
        self.receiver_email = app.config['NGANLUONG_RECEIVER_EMAIL']
        self.api_url = app.config['NGANLUONG_URL']

    def _md5(self, text):
        return hashlib.md5(text.encode('utf-8')).hexdigest()

    def create_payment_url(self, order_code, total_amount, buyer_name,
                           buyer_email, buyer_phone, order_description='',
                           payment_method='ATM_ONLINE', bank_code=''):
        """
        Tạo URL thanh toán qua Ngân Lượng.

        payment_method options:
            - ATM_ONLINE: Thẻ ATM nội địa
            - ATM_OFFLINE: Chuyển khoản ngân hàng
            - NH_OFFLINE: Thanh toán tại ngân hàng
            - VISA: Thẻ Visa/Master
            - IB_ONLINE: Internet Banking
            - CREDIT_CARD_PREPAID: Thẻ trả trước quốc tế
            - NL: Ví Ngân Lượng
        """
        return_url = url_for('payment_return', _external=True)
        cancel_url = url_for('payment_cancel', _external=True)
        notify_url = url_for('payment_notify', _external=True)

        checksum_str = (
            f"{self.merchant_id} {self.merchant_password} "
            f"{order_code} {int(total_amount)} "
            f"{buyer_name} {buyer_email} {buyer_phone} "
            f"{return_url} {cancel_url} {notify_url} "
        )
        checksum = self._md5(checksum_str)

        params = {
            'merchant_id': self.merchant_id,
            'merchant_password': self._md5(self.merchant_password),
            'version': self.VERSION,
            'function': 'SetExpressCheckout',
            'receiver_email': self.receiver_email,
            'order_code': order_code,
            'total_amount': str(int(total_amount)),
            'payment_method': payment_method,
            'bank_code': bank_code,
            'payment_type': '1',
            'order_description': order_description or f'Thanh toan don hang {order_code}',
            'tax_amount': '0',
            'fee_shipping': '0',
            'discount_amount': '0',
            'return_url': return_url,
            'cancel_url': cancel_url,
            'notify_url': notify_url,
            'buyer_fullname': buyer_name,
            'buyer_email': buyer_email,
            'buyer_mobile': buyer_phone,
            'cur_code': 'vnd',
            'lang_code': 'vi',
        }

        try:
            response = requests.post(self.api_url, data=params, timeout=30)
            response.raise_for_status()
            result = self._parse_response(response.text)
            return result
        except requests.RequestException as e:
            return {'error_code': '-1', 'description': str(e)}

    def verify_payment(self, token):
        """Xác nhận trạng thái thanh toán từ Ngân Lượng."""
        params = {
            'merchant_id': self.merchant_id,
            'merchant_password': self._md5(self.merchant_password),
            'version': self.VERSION,
            'function': 'GetTransactionDetail',
            'token': token,
        }

        try:
            response = requests.post(self.api_url, data=params, timeout=30)
            response.raise_for_status()
            result = self._parse_response(response.text)
            return result
        except requests.RequestException as e:
            return {'error_code': '-1', 'description': str(e)}

    def _parse_response(self, response_text):
        """Parse response XML/text from Ngân Lượng API."""
        result = {}
        if not response_text:
            return {'error_code': '-1', 'description': 'Empty response'}

        for line in response_text.strip().split('\n'):
            line = line.strip()
            if '=' in line:
                key, _, value = line.partition('=')
                result[key.strip()] = value.strip()

        return result


BANK_LIST = {
    'ATM_ONLINE': [
        {'code': 'NCB', 'name': 'Ngân hàng NCB'},
        {'code': 'SACOMBANK', 'name': 'Ngân hàng Sacombank'},
        {'code': 'EXIMBANK', 'name': 'Ngân hàng Eximbank'},
        {'code': 'ACB', 'name': 'Ngân hàng ACB'},
        {'code': 'DONGABANK', 'name': 'Ngân hàng Đông Á'},
        {'code': 'TECHCOMBANK', 'name': 'Ngân hàng Techcombank'},
        {'code': 'MB', 'name': 'Ngân hàng MB'},
        {'code': 'VIB', 'name': 'Ngân hàng VIB'},
        {'code': 'MARITIMEBANK', 'name': 'Ngân hàng Maritime Bank'},
        {'code': 'VPBANK', 'name': 'Ngân hàng VPBank'},
        {'code': 'HDBANK', 'name': 'Ngân hàng HDBank'},
        {'code': 'NAMABANK', 'name': 'Ngân hàng Nam Á'},
        {'code': 'OCB', 'name': 'Ngân hàng OCB'},
        {'code': 'BIDV', 'name': 'Ngân hàng BIDV'},
        {'code': 'VIETINBANK', 'name': 'Ngân hàng Vietinbank'},
        {'code': 'VIETCOMBANK', 'name': 'Ngân hàng Vietcombank'},
        {'code': 'AGRIBANK', 'name': 'Ngân hàng Agribank'},
        {'code': 'SHB', 'name': 'Ngân hàng SHB'},
        {'code': 'TPBANK', 'name': 'Ngân hàng TPBank'},
    ],
    'IB_ONLINE': [
        {'code': 'BIDV', 'name': 'BIDV Internet Banking'},
        {'code': 'VIETINBANK', 'name': 'Vietinbank Internet Banking'},
        {'code': 'VIETCOMBANK', 'name': 'Vietcombank Internet Banking'},
        {'code': 'ACB', 'name': 'ACB Internet Banking'},
        {'code': 'SACOMBANK', 'name': 'Sacombank Internet Banking'},
        {'code': 'TECHCOMBANK', 'name': 'Techcombank Internet Banking'},
    ],
}
