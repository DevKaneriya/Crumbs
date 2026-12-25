from datetime import timedelta
from pathlib import Path
from email.utils import formataddr, parseaddr
import os
from dotenv import load_dotenv
import dj_database_url

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from .env file
env_path = BASE_DIR / '.env'
if env_path.exists():
    load_dotenv(env_path)


# Quick-start development settings - unsuitable for production
# https://docs.djangoproject.com/en/6.0/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'django-insecure-f-a61&wq+hc@j!eovw$0#m@$p9r#ow(eb2rw@2pm!mhl*)h11s')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG_ENV = os.environ.get('DEBUG', 'True')
DEBUG = DEBUG_ENV.lower() in ('true', '1', 'yes')
print(f"DEBUG environment variable: '{DEBUG_ENV}' -> DEBUG={DEBUG}")

ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', 'localhost,127.0.0.1,testserver').split(',')


# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'drf_spectacular',
    'corsheaders',
    'django_filters',
    'rest_framework_simplejwt.token_blacklist',
    'accounts',
    'catalog',
    'blogs',
    'orders',
    'kb',
    'chatbot',
]


MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',  # Serve static files
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'main.urls'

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

WSGI_APPLICATION = 'main.wsgi.application'


# Database
# Configure database via environment variables for production
# Render provides DATABASE_URL, parse it with dj-database-url if available
import dj_database_url

DATABASE_URL = os.environ.get('DATABASE_URL')

if DATABASE_URL:
    # Production: use DATABASE_URL from Render
    DATABASES = {
        # Neon (serverless Postgres) scales to zero and drops idle connections, so keep
        # persistent connections short-lived and health-check them before reuse.
        'default': dj_database_url.parse(
            DATABASE_URL,
            conn_max_age=int(os.environ.get('DB_CONN_MAX_AGE', '60')),
            conn_health_checks=True,
        )
    }
    DATABASES['default'].setdefault('OPTIONS', {})['connect_timeout'] = 15
    # Required when connecting through Neon's PgBouncer pooler (transaction mode)
    DATABASES['default']['DISABLE_SERVER_SIDE_CURSORS'] = True
else:
    # Development: use individual DB settings or default to SQLite
    DATABASES = {
        'default': {
            'ENGINE': os.environ.get('DB_ENGINE', 'django.db.backends.sqlite3'),
            'NAME': os.environ.get('DB_NAME', str(BASE_DIR / 'db.sqlite3')),
            'USER': os.environ.get('DB_USER', ''),
            'PASSWORD': os.environ.get('DB_PASSWORD', ''),
            'HOST': os.environ.get('DB_HOST', ''),
            'PORT': os.environ.get('DB_PORT', ''),
        }
    }


# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True


# Static files
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

# WhiteNoise configuration for serving static files
STORAGES = {
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

# Media files
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'


CORS_ALLOW_CREDENTIALS = True

# Parse CORS origins from environment
cors_origins_str = os.environ.get('CORS_ALLOWED_ORIGINS', 'http://localhost:4200,http://127.0.0.1:4200')
CORS_ALLOWED_ORIGINS = [origin.strip() for origin in cors_origins_str.split(',')]

# Parse CSRF trusted origins from environment
csrf_origins_str = os.environ.get('CSRF_TRUSTED_ORIGINS', 'http://localhost:4200,http://127.0.0.1:4200')
CSRF_TRUSTED_ORIGINS = [origin.strip() for origin in csrf_origins_str.split(',')]

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'accounts.authentication.CookieJWTAuthentication',
    ),
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
}

SPECTACULAR_SETTINGS = {
    'TITLE': 'Crumbs API',
    'VERSION': '1.0.0',
}

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),   # 1 hour — practical for dev/test
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'UPDATE_LAST_LOGIN': True,
}

AUTH_COOKIE_ACCESS = 'access_token'
AUTH_COOKIE_REFRESH = 'refresh_token'
AUTH_COOKIE_MAX_AGE_ACCESS = 60 * 60        # 1 hour — matches ACCESS_TOKEN_LIFETIME
AUTH_COOKIE_MAX_AGE_REFRESH = 60 * 60 * 24 * 7
AUTH_COOKIE_SECURE = not DEBUG  # True in production (HTTPS only)
AUTH_COOKIE_HTTP_ONLY = True
# Browsers reject SameSite=None cookies that aren't Secure, so plain-http local dev uses Lax
# (localhost:4200 -> localhost:8001 is same-site, so Lax cookies are still sent).
AUTH_COOKIE_SAMESITE = 'None' if AUTH_COOKIE_SECURE else 'Lax'

# Security Settings for Production
if not DEBUG:
    # HTTPS/SSL Settings
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = 'DENY'
    
    # HSTS (HTTP Strict Transport Security)
    SECURE_HSTS_SECONDS = 31536000  # 1 year
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    
    # Security headers
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    
    # Cross-Origin policies for cross-domain cookie support
    SECURE_CROSS_ORIGIN_OPENER_POLICY = None  # Allow cross-origin cookies



# Email Configuration
# For development: prints emails to console
# For production: sends real emails via Gmail SMTP

USE_REAL_EMAIL = os.environ.get('USE_REAL_EMAIL', 'False').lower() == 'true'
EMAIL_FROM_NAME = os.environ.get('EMAIL_FROM_NAME', 'Crumbs')
# HTTPS email API key. Required on Render's free plan, which blocks SMTP ports.
BREVO_API_KEY = os.environ.get('BREVO_API_KEY', '').strip()
EMAIL_TIMEOUT = 15  # seconds; without it an unreachable mail server hangs the sender

if BREVO_API_KEY:
    EMAIL_BACKEND = 'accounts.email_backends.BrevoEmailBackend'
    # Must be a sender address verified in the Brevo account.
    _from = os.environ.get('DEFAULT_FROM_EMAIL', '').strip() or os.environ.get('EMAIL_HOST_USER', '')
    DEFAULT_FROM_EMAIL = formataddr((EMAIL_FROM_NAME, parseaddr(_from)[1])) if _from else ''
elif USE_REAL_EMAIL:
    # Production email settings (Gmail SMTP)
    EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
    EMAIL_HOST = 'smtp.gmail.com'
    EMAIL_PORT = 587
    EMAIL_USE_TLS = True
    EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER', '')
    EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD', '')
    # Gmail SMTP can only send as the signed-in account. A From address on another domain
    # (e.g. noreply@crumbs.com) fails SPF/DMARC checks and lands in spam, so fall back to it.
    _from = os.environ.get('DEFAULT_FROM_EMAIL', '').strip()
    if not _from or parseaddr(_from)[1].lower() != EMAIL_HOST_USER.lower():
        _from = EMAIL_HOST_USER
    DEFAULT_FROM_EMAIL = formataddr((EMAIL_FROM_NAME, parseaddr(_from)[1])) if _from else ''
    
    # Validate email settings
    if not EMAIL_HOST_USER or not EMAIL_HOST_PASSWORD:
        print("WARNING: Email credentials not set. Set EMAIL_HOST_USER and EMAIL_HOST_PASSWORD environment variables.")
else:
    # Development: print emails to console
    EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
    DEFAULT_FROM_EMAIL = formataddr((EMAIL_FROM_NAME, 'noreply@crumbs.local'))

# Password Reset Token Configuration
PASSWORD_RESET_TIMEOUT = 3600  # 1 hour in seconds

# Frontend URL for password reset
FRONTEND_URL = os.environ.get('FRONTEND_URL', 'http://localhost:4200')


# ===========================================================================
# Razorpay Payment Gateway
# ===========================================================================
RAZORPAY_KEY_ID = os.environ.get('RAZORPAY_KEY_ID', '')
RAZORPAY_KEY_SECRET = os.environ.get('RAZORPAY_KEY_SECRET', '')
RAZORPAY_WEBHOOK_SECRET = os.environ.get('RAZORPAY_WEBHOOK_SECRET', '')


# Logging Configuration
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
        },
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': BASE_DIR / 'logs' / 'django.log',
            'maxBytes': 1024 * 1024 * 10,  # 10 MB
            'backupCount': 5,
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console', 'file'],
            'level': os.environ.get('DJANGO_LOG_LEVEL', 'INFO'),
            'propagate': False,
        },
        'accounts': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': False,
        },
        'chatbot': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}

# Create logs directory if it doesn't exist
(BASE_DIR / 'logs').mkdir(exist_ok=True)

# Default Auto Field
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Celery Configuration Options
CELERY_BROKER_URL = os.environ.get('CELERY_BROKER_URL', 'redis://localhost:6379/0')
CELERY_RESULT_BACKEND = os.environ.get('CELERY_RESULT_BACKEND', 'redis://localhost:6379/0')
CELERY_ACCEPT_CONTENT = ['application/json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = TIME_ZONE

CELERY_BROKER_TRANSPORT_OPTIONS = {
    'redis_client_kwargs': {
        'protocol': 2
    }
}
CELERY_RESULT_BACKEND_TRANSPORT_OPTIONS = {
    'redis_client_kwargs': {
        'protocol': 2
    }
}

# Run Celery tasks synchronously (no worker needed for free tier)
# Set RUN_CELERY_SYNC=True in environment to run tasks immediately
RUN_CELERY_SYNC = os.environ.get('RUN_CELERY_SYNC', 'True').lower() == 'true'

if RUN_CELERY_SYNC:
    # Tasks execute immediately in the same process (no worker needed)
    CELERY_TASK_ALWAYS_EAGER = True
    CELERY_TASK_EAGER_PROPAGATES = True

# Cache Backend — Redis in production, in-memory in development
REDIS_URL = os.environ.get('REDIS_URL', '')

if REDIS_URL:
    # Production: use Redis
    # CONNECTION_POOL_KWARGS protocol=2 forces RESP2, required for Redis <= 6
    # (redis-py v4+ defaults to RESP3 via HELLO 3, which Redis 5 doesn't support)
    CACHES = {
        "default": {
            "BACKEND": "django_redis.cache.RedisCache",
            "LOCATION": REDIS_URL,
            "OPTIONS": {
                "CLIENT_CLASS": "django_redis.client.DefaultClient",
                # A Redis outage/restart must degrade to cache misses, never a 500
                "IGNORE_EXCEPTIONS": True,
                "SOCKET_CONNECT_TIMEOUT": 5,
                "SOCKET_TIMEOUT": 5,
                "CONNECTION_POOL_KWARGS": {
                    "protocol": 2,
                },
            }
        }
    }
    DJANGO_REDIS_IGNORE_EXCEPTIONS = True
    DJANGO_REDIS_LOG_IGNORED_EXCEPTIONS = True
else:
    # Development: use fast in-memory cache (no Redis needed)
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        }
    }



# ===========================================================================
# Store / support hours (used by the chatbot for handoff messages)
# ===========================================================================
STORE_TIMEZONE = os.environ.get('STORE_TIMEZONE', 'Asia/Kolkata')
STORE_SUPPORT_START_HOUR = int(os.environ.get('STORE_SUPPORT_START_HOUR', '9'))   # Mon–Fri
STORE_SUPPORT_END_HOUR = int(os.environ.get('STORE_SUPPORT_END_HOUR', '17'))


# ===========================================================================
# Chatbot (LangChain). The widget stays hidden until an API key is set.
# ===========================================================================
CHATBOT_ENABLED = os.environ.get('CHATBOT_ENABLED', 'True').lower() in ('true', '1', 'yes')
CHATBOT_PROVIDER = os.environ.get('CHATBOT_PROVIDER', 'google_genai')        # any LangChain init_chat_model provider
CHATBOT_MODEL = os.environ.get('CHATBOT_MODEL', 'gemini-3.5-flash-lite')
CHATBOT_API_KEY = os.environ.get('CHATBOT_API_KEY', '')                   # or the provider's env var, e.g. ANTHROPIC_API_KEY
CHATBOT_EFFORT = os.environ.get('CHATBOT_EFFORT', 'low')                  # Anthropic only: low | medium | high
CHATBOT_REFUSAL_FALLBACK = os.environ.get('CHATBOT_REFUSAL_FALLBACK', 'True').lower() in ('true', '1', 'yes')
CHATBOT_MAX_TOKENS = int(os.environ.get('CHATBOT_MAX_TOKENS', '4096'))
CHATBOT_TIMEOUT_SECONDS = int(os.environ.get('CHATBOT_TIMEOUT_SECONDS', '60'))
CHATBOT_MAX_TOOL_STEPS = int(os.environ.get('CHATBOT_MAX_TOOL_STEPS', '8'))
CHATBOT_HISTORY_MESSAGES = int(os.environ.get('CHATBOT_HISTORY_MESSAGES', '20'))
CHATBOT_RATE_LIMIT_MESSAGES = int(os.environ.get('CHATBOT_RATE_LIMIT_MESSAGES', '20'))   # per IP ...
CHATBOT_RATE_LIMIT_WINDOW = int(os.environ.get('CHATBOT_RATE_LIMIT_WINDOW', '300'))      # ... per 5 minutes
CHATBOT_SESSION_DAILY_LIMIT = int(os.environ.get('CHATBOT_SESSION_DAILY_LIMIT', '150'))
CHATBOT_NOTIFY_EMAIL = os.environ.get('CHATBOT_NOTIFY_EMAIL', '')  # defaults to the store email in the KB
CHATBOT_ASSISTANT_NAME = os.environ.get('CHATBOT_ASSISTANT_NAME', 'Crumbs Assistant')
