from django.urls import path
from .views import CartCreate, AddCartItem, ViewCart, CartItemDetail

urlpatterns = [
    path('carts/', CartCreate.as_view(), name='cart-create'),
    path('cart-items/', AddCartItem.as_view(), name='add-cart-item'),
    path('cart-items/<int:item_id>/', CartItemDetail.as_view(), name='cart-item-detail'),
    path('carts/<int:customer_id>/', ViewCart.as_view(), name='view-cart'),
]
