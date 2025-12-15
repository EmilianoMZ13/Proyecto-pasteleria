from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('crear/', views.crear_pedido, name='crear_pedido'),
    path('cart/add/', views.add_to_cart, name='cart_add'),
    path('cart/', views.view_cart, name='cart_view'),
    path('cart/update/', views.update_cart_item, name='cart_update'),
    path('cart/remove/', views.remove_cart_item, name='cart_remove'),
    path('cart/checkout/', views.cart_checkout, name='cart_checkout'),
    path('detalle/<int:pedido_id>/partial/', views.pedido_partial, name='pedido_partial'),
    path('detalle/<int:pedido_id>/json/', views.pedido_json, name='pedido_json'),
    path('marcar-listo/<int:pedido_id>/', views.marcar_pedido_listo, name='pedido_marcar_listo'),
]