from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/repostero/', views.dashboard_repostero, name='dashboard_repostero'),
    path('dashboard/recepcionista/', views.dashboard_recepcionista, name='dashboard_recepcionista'),
    path('dashboard/cliente/', views.dashboard_cliente, name='dashboard_cliente'),
    path('registro/', views.registro_cliente, name='registro_cliente'),
    path('crear-pedido/', views.crear_pedido_recepcionista, name='crear_pedido_recepcionista'),
]
