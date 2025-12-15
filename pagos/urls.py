from django.urls import path
from . import views

app_name = 'pagos'

urlpatterns = [
	path('seleccionar/<int:pedido_id>/', views.seleccionar_metodo, name='seleccionar_metodo'),
	path('procesar/<int:pedido_id>/', views.procesar_pago, name='procesar_pago'),
	path('confirmacion/<int:pedido_id>/', views.confirmacion_pago, name='confirmacion_pago'),
	path('comprobante/<int:pedido_id>/', views.descargar_comprobante, name='descargar_comprobante'),
]