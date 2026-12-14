from django.urls import path

from .views import (
    hello,
    products,
    product_detail,
    register,
    cart,
    cart_item_detail,
    checkout,
)


urlpatterns = [
    path(
        "hello/",
        hello,
        name="hello"
    ),

    path(
        "auth/register/",
        register,
        name="register"
    ),

    path(
        "products/",
        products,
        name="products"
    ),

    path(
        "products/<int:pk>/",
        product_detail,
        name="product-detail"
    ),

    path(
        "cart/",
        cart,
        name="cart"
    ),

    path(
        "cart/items/<int:pk>/",
        cart_item_detail,
        name="cart-item-detail"
    ),
    path(
    "checkout/",
    checkout,
    name="checkout"
    ),
]