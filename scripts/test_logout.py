import os
import sys
import pathlib
import django

print('Running logout test script...')

PROJECT_ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pasteleria_project.settings')
django.setup()

from django.test import Client
from usuarios.models import Usuario
from django.conf import settings

if 'testserver' not in settings.ALLOWED_HOSTS:
    settings.ALLOWED_HOSTS.append('testserver')

USERNAME = 'logout_test_user'
PASSWORD = 'testpass123'

user, created = Usuario.objects.get_or_create(username=USERNAME, defaults={
    'first_name': 'Test',
    'last_name': 'Logout',
    'tipo_usuario': 'cliente',
})
if created:
    user.set_password(PASSWORD)
    user.save()
else:
    user.set_password(PASSWORD)
    user.save()

client = Client()

login_response = client.post('/login/', {'username': USERNAME, 'password': PASSWORD})
print('Login response status:', login_response.status_code)
if login_response.status_code in (301, 302):
    print('Login redirected to:', login_response.headers.get('Location'))

logout_response = client.get('/logout/', follow=False)
print('Logout response status:', logout_response.status_code)
if logout_response.status_code in (301, 302):
    print('Logout redirects to:', logout_response.headers.get('Location'))
    loc = logout_response.headers.get('Location')
    if loc:
        print('Redirect path:', loc)

logout_follow = client.get('/logout/', follow=True)
print('Logout follow final status:', logout_follow.status_code)
print('Final redirected path (client):', getattr(logout_follow, 'redirect_chain', []))
print('Current path after follow (simulated):', logout_follow.request.get('PATH_INFO'))

print('\nTest complete.')
