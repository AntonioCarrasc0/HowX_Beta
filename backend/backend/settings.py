from pathlib import Path
from datetime import timedelta
from dotenv import load_dotenv
import os

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# ------------------------------------------------------------------ #
#  SEGURIDAD                                                           #
# ------------------------------------------------------------------ #
SECRET_KEY = os.getenv('SECRET_KEY', 'django-insecure-local-dev-key-change-in-prod')

DEBUG = os.getenv('DEBUG', 'True') == 'True'

# En producción Railway inyecta RAILWAY_PUBLIC_DOMAIN automáticamente.
# En local dejamos "*" para no bloquear el desarrollo.
_railway_domain = os.getenv('RAILWAY_PUBLIC_DOMAIN', '')
ALLOWED_HOSTS = ['*'] if DEBUG else [_railway_domain, f'www.{_railway_domain}']

# ------------------------------------------------------------------ #
#  APLICACIONES                                                        #
# ------------------------------------------------------------------ #
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'api',
    'users',
    'products',
    'courses',
    'activity',
    'payments',
    'shipments',
    'notifications',
    'howx_agent',
    'analytics',
    'rest_framework',
    'corsheaders',
]

# ------------------------------------------------------------------ #
#  MIDDLEWARE  (whitenoise debe ir justo después de SecurityMiddleware) #
# ------------------------------------------------------------------ #
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',      # ← sirve estáticos en producción
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'backend.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'backend.wsgi.application'

# ------------------------------------------------------------------ #
#  BASE DE DATOS                                                       #
# ------------------------------------------------------------------ #
# Railway inyecta DATABASE_URL automáticamente al añadir el plugin
# de PostgreSQL. Lo usamos si existe; si no, caemos a SQLite en local.
import dj_database_url
import sys

_db_url = os.getenv('DATABASE_URL', '')
print(f"[HOWX] DATABASE_URL present={bool(_db_url)} len={len(_db_url)} DEBUG={DEBUG}", file=sys.stderr, flush=True)

if _db_url:
    DATABASES = {
        'default': dj_database_url.config(
            default=_db_url,
            conn_max_age=600,
            ssl_require=not DEBUG,
        )
    }
    print(f"[HOWX] DB host={DATABASES['default'].get('HOST')} name={DATABASES['default'].get('NAME')}", file=sys.stderr, flush=True)
else:
    if not DEBUG:
        raise RuntimeError(
            "DATABASE_URL is not set. Add it to the Railway backend service variables."
        )
    DATABASES = {
        'default': {
            'ENGINE':   'django.db.backends.postgresql',
            'NAME':     os.getenv('DB_NAME',     'howx_db'),
            'USER':     os.getenv('DB_USER',     ''),
            'PASSWORD': os.getenv('DB_PASSWORD', ''),
            'HOST':     os.getenv('DB_HOST',     'localhost'),
            'PORT':     os.getenv('DB_PORT',     '5432'),
        }
    }

# ------------------------------------------------------------------ #
#  AUTENTICACIÓN JWT                                                   #
# ------------------------------------------------------------------ #
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
}

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME':  timedelta(minutes=30),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),
}

# ------------------------------------------------------------------ #
#  CORS                                                                #
# ------------------------------------------------------------------ #
_frontend_url = os.getenv('FRONTEND_URL', '')
if DEBUG:
    CORS_ALLOW_ALL_ORIGINS = True
else:
    CORS_ALLOWED_ORIGINS = [u for u in [_frontend_url] if u]
    CORS_ALLOW_ALL_ORIGINS = False

CORS_ALLOW_CREDENTIALS = True

# ------------------------------------------------------------------ #
#  ARCHIVOS ESTÁTICOS Y MEDIA                                          #
# ------------------------------------------------------------------ #
STATIC_URL  = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

MEDIA_URL  = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# ------------------------------------------------------------------ #
#  INTERNACIONALIZACIÓN                                                #
# ------------------------------------------------------------------ #
LANGUAGE_CODE = 'es-es'
TIME_ZONE     = 'Europe/Madrid'
USE_I18N      = True
USE_TZ        = True

# ------------------------------------------------------------------ #
#  MISC                                                                #
# ------------------------------------------------------------------ #
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]
