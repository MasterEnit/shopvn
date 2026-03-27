document.addEventListener('DOMContentLoaded', function () {

    // Quantity buttons on product detail page
    document.querySelectorAll('.qty-btn').forEach(function (btn) {
        btn.addEventListener('click', function () {
            var input = this.closest('.input-group').querySelector('.qty-input');
            var val = parseInt(input.value) || 1;
            var max = parseInt(input.getAttribute('max')) || 999;
            if (this.dataset.action === 'plus' && val < max) {
                input.value = val + 1;
            } else if (this.dataset.action === 'minus' && val > 1) {
                input.value = val - 1;
            }
        });
    });

    // AJAX add to cart
    document.querySelectorAll('.add-to-cart-btn').forEach(function (btn) {
        btn.addEventListener('click', function (e) {
            var form = this.closest('form');
            if (!form) return;

            e.preventDefault();
            var formData = new FormData(form);

            fetch(form.action, {
                method: 'POST',
                body: formData,
                headers: { 'X-Requested-With': 'XMLHttpRequest' }
            })
            .then(function (res) { return res.json(); })
            .then(function (data) {
                if (data.success) {
                    var badge = document.getElementById('cart-badge');
                    if (badge) {
                        badge.textContent = data.cart_count;
                        badge.style.display = 'inline';
                    } else {
                        var cartLink = document.querySelector('a[href*="gio-hang"]');
                        if (cartLink) {
                            var newBadge = document.createElement('span');
                            newBadge.className = 'badge bg-danger cart-badge';
                            newBadge.id = 'cart-badge';
                            newBadge.textContent = data.cart_count;
                            cartLink.classList.add('position-relative');
                            cartLink.appendChild(newBadge);
                        }
                    }
                    showToast('Đã thêm vào giỏ hàng!');
                }
            })
            .catch(function () {
                form.submit();
            });
        });
    });

    // Toast notification
    function showToast(message) {
        var toast = document.createElement('div');
        toast.className = 'toast-notification';
        toast.innerHTML = '<i class="bi bi-check-circle me-2"></i>' + message;
        toast.style.cssText = 'position:fixed;bottom:20px;right:20px;background:#22c55e;color:#fff;' +
            'padding:12px 20px;border-radius:10px;z-index:9999;font-weight:500;' +
            'box-shadow:0 4px 15px rgba(0,0,0,0.15);animation:slideUp 0.3s ease;';
        document.body.appendChild(toast);
        setTimeout(function () {
            toast.style.opacity = '0';
            toast.style.transition = 'opacity 0.3s';
            setTimeout(function () { toast.remove(); }, 300);
        }, 2500);
    }

    // Auto-dismiss alerts
    document.querySelectorAll('.alert-dismissible').forEach(function (alert) {
        setTimeout(function () {
            var btn = alert.querySelector('.btn-close');
            if (btn) btn.click();
        }, 5000);
    });
});
