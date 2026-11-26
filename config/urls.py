from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView

# Importaciones de ViewSets
from apps.catalogo.views import CategoriaViewSet, ProductoViewSet, ReseñaViewSet
from apps.carrito.views import CarritoViewSet
from apps.ordenes.views import OrdenViewSet
from apps.usuarios.views import UsuarioViewSet

# Router principal
router = DefaultRouter()
router.register(r'categorias', CategoriaViewSet, basename='categoria')
router.register(r'productos', ProductoViewSet, basename='producto')
router.register(r'resenas', ReseñaViewSet, basename='resena')
router.register(r'carrito', CarritoViewSet, basename='carrito')
router.register(r'ordenes', OrdenViewSet, basename='orden')
router.register(r'usuarios', UsuarioViewSet, basename='usuario')

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),

    # Autenticación (Token)
    path('api/token/', obtain_auth_token, name='api_token'),

    # API REST
    path('api/', include(router.urls)),

    # Documentación OpenAPI 3.0
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
]

# Servir media en desarrollo
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)