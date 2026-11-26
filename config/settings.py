"""
Configuración del proyecto TecnoMarket Perú.
API RESTful para e-commerce de productos tecnológicos.
"""
from pathlib import Path
from datetime import timedelta

# ------------------------------------------------------------------
# RUTAS BASE
# ------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent

# ------------------------------------------------------------------
# SEGURIDAD
# ------------------------------------------------------------------
SECRET_KEY = 'django-insecure-tecnomarket-cambiar-en-produccion-2026'
DEBUG = True
ALLOWED_HOSTS = ['*']  # En producción: ['tecnomarket.pe', 'api.tecnomarket.pe']

# ------------------------------------------------------------------
# APLICACIONES INSTALADAS
# ------------------------------------------------------------------
INSTALLED_APPS = [
    # Django base
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Terceros
    'rest_framework',
    'rest_framework.authtoken',        # Token auth
    'django_filters',                  # Filtros
    'corsheaders',                     # CORS
    'drf_spectacular',                 # OpenAPI / Swagger

    # Apps locales (se irán creando)
        # Apps locales (se irán creando)
    'apps.usuarios',
    'apps.catalogo',   
    'apps.carrito',   
    'apps.ordenes',    
]

# ------------------------------------------------------------------
# MIDDLEWARE (CORS debe ir antes de CommonMiddleware)
# ------------------------------------------------------------------
MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',          # ← primero
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

# ------------------------------------------------------------------
# BASE DE DATOS (SQLite para práctica; PostgreSQL en producción)
# ------------------------------------------------------------------
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# ------------------------------------------------------------------
# VALIDACIÓN DE CONTRASEÑAS
# ------------------------------------------------------------------
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# ------------------------------------------------------------------
# MODELO DE USUARIO PERSONALIZADO
# ------------------------------------------------------------------
AUTH_USER_MODEL = 'usuarios.Usuario'

# ------------------------------------------------------------------
# INTERNACIONALIZACIÓN
# ------------------------------------------------------------------
LANGUAGE_CODE = 'es-pe'
TIME_ZONE = 'America/Lima'
USE_I18N = True
USE_TZ = True

# ------------------------------------------------------------------
# ARCHIVOS ESTÁTICOS Y MEDIA (imágenes de productos)
# ------------------------------------------------------------------
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ==================================================================
# CONFIGURACIÓN DE DJANGO REST FRAMEWORK
# ==================================================================
REST_FRAMEWORK = {
    # --- Autenticación: Token (default) + Session (admin web) + JWT (mobile) ---
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.TokenAuthentication',
        'rest_framework_simplejwt.authentication.JWTAuthentication',
        'rest_framework.authentication.SessionAuthentication',
    ],

    # --- Permisos por defecto: solo lectura para no autenticados ---
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticatedOrReadOnly',
    ],

    # --- Paginación por defecto: 24 items por página (productos) ---
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 24,

    # --- Filtros por defecto ---
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ],

    # --- Throttling (RF5) ---
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '60/hour',          # Catálogo público
        'user': '2000/hour',        # Usuarios autenticados
        'checkout': '10/hour',      # Checkout custom
        'search': '100/hour',       # Búsquedas custom
    },

    # --- Documentación OpenAPI ---
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
}

# ==================================================================
# SIMPLE JWT (opcional para mobile)
# ==================================================================
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),
    'AUTH_HEADER_TYPES': ('Bearer',),
}

# ==================================================================
# CORS (RF7)
# ==================================================================
CORS_ALLOWED_ORIGINS = [
    'https://tecnomarket.pe',
    'https://app.tecnomarket.pe',
    'https://admin.tecnomarket.pe',
    # Para desarrollo local:
    'http://localhost:3000',
    'http://127.0.0.1:3000',
]
CORS_ALLOW_CREDENTIALS = True

# CSRF: las APIs usan tokens, pero el admin web mantiene CSRF
CSRF_TRUSTED_ORIGINS = [
    'https://tecnomarket.pe',
    'https://app.tecnomarket.pe',
    'https://admin.tecnomarket.pe',
]

# ==================================================================
# DRF SPECTACULAR (Swagger / ReDoc)
# ==================================================================
SPECTACULAR_SETTINGS = {
    'TITLE': 'TecnoMarket Perú API',
    'DESCRIPTION': 'API RESTful para e-commerce de productos tecnológicos. '
                   'Soporta catálogo, carrito, órdenes y reseñas.',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
    'COMPONENT_SPLIT_REQUEST': True,
    'SORT_OPERATIONS': True,
    'SWAGGER_UI_SETTINGS': {
        'persistAuthorization': True,
        'displayOperationId': True,
    },
}

# ==================================================================
# LOGGING (para auditoría de throttling)
# ==================================================================
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '[{asctime}] {levelname} {name} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': 'INFO',
        },
    },
}