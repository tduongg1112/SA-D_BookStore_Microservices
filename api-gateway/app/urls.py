from django.urls import path, re_path
from .views import proxy_request, home_view, books_view, customers_view, orders_view, profileEdit

urlpatterns = [
    # Trang chủ giao diện Frontend chạy ở path rỗng
    path('', home_view, name='home'),
    path('profile/', profileEdit, name='profile-edit'),
    path('ui/books/', books_view, name='ui_books'),
    path('ui/customers/', customers_view, name='ui_customers'),
    path('ui/orders/', orders_view, name='ui_orders'),
    
    # Mọi đường dẫn REST API (như /books/, /carts/) sẽ được bắt bởi Regex Proxy
    re_path(r'^(?P<path>.*)$', proxy_request),
]
