from django.contrib import admin
from django.urls import path, include, reverse_lazy
from django.views.generic import RedirectView
from django.contrib.auth import views as auth_views
from django.contrib.auth import logout as auth_logout
from django.http import HttpResponseRedirect
from django.conf import settings
from django.conf.urls.static import static
from usuarios import views as usuarios_views


def admin_logout(request):
    auth_logout(request)
    return HttpResponseRedirect(reverse_lazy('admin:login'))

urlpatterns = [
    path('admin/logout/', admin_logout, name='admin_logout'),
    path('admin/', admin.site.urls),
    path('', RedirectView.as_view(url='/dashboard/'), name='home'),
    path('dashboard/', include([
        path('', RedirectView.as_view(url='/usuarios/dashboard/cliente/'), name='dashboard'),
        path('pedidos/', include('pedidos.urls')),
    ])),
    path('usuarios/', include('usuarios.urls')),
    path('menu/', include('menu.urls')),
    path('inventario/', include('inventario.urls')),
    path('pagos/', include('pagos.urls')),
    path('login/', usuarios_views.LoginRedirectView.as_view(), name='login'),
    path('login/cliente/', usuarios_views.LoginClienteView.as_view(), name='login_cliente'),
    path('login/personal/', usuarios_views.LoginPersonalView.as_view(), name='login_personal'),
    path('logout/', usuarios_views.logout_and_redirect, name='logout'),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)