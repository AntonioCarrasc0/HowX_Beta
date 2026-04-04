"""
URL configuration for backend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

# Importaciones para crear Usuario
from api.views import CreateUserView
    # Una vez creemos el user, podemos usar las vistas siguientes para obtener tokens de authentication para dicho user. 
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView 
    # TokenObtainPairView, TokenRefreshView son prebuilt views que nos permiten obtener nuestros acces/refresh token; y refrescar el token.

urlpatterns = [
    path('admin/', admin.site.urls),
    # Paths
    path ("api/user/register/", CreateUserView.as_view(), name = "register"), # Para crear el User
    path("api/token/", TokenObtainPairView.as_view(), name = "get_token"), # Para obtener el token de authentication. 
    path("api/token/refresh/", TokenRefreshView.as_view(), name ="refresh"), # Para refrescar el token de authentication. 
    path("api-auth/", include("rest_framework.urls")), # Para incluir todas las urls de rest_framework.urls. Estas las necesitamos para que funcione correctamente. 
    path("api/", include("api.urls")), # Si la url contiene "api/"" y no está listada anteriormente, seguimos las indicaciones del urls.py dentro de api folder 
    
    # Importaciones de APPs (USAMOS /api/ para indicar que estas rutas corresponden con datos (JSON) y no páginas html:
    path("api/activity/", include("activity.urls", namespace="activity")), # IMPORTAMOS URLs de ACTIVITY
    path("api/analytics/", include("analytics.urls", namespace="analytics")), # IMPORTAMOS URLs de ANALYTICS.
    path("api/courses/", include("courses.urls", namespace="courses")), # IMPORTAMOS URLs de COURSES.
    path("api/howx_agent/", include("howx_agent.urls", namespace="howx_agent")), # IMPORTAMOS URLs de HOWX_AGENT.
    path("api/notifications/", include("notifications.urls", namespace="notifications")), # IMPORTAMOS URLs de NOTIFICATIONS.
    path("api/payments/", include("payments.urls", namespace="payments")), # IMPORTAMOS URLs de PAYMENTS.
    path("api/products/", include("products.urls", namespace="products")), # IMPORTAMOS URLs de PRODUCTS.
    path("api/shipments/", include("shipments.urls", namespace="shipments")), # IMPORTAMOS URLs de SHIPMENTS.
    path("api/users/", include("users.urls", namespace="users")), # IMPORTAMOS URLs de USERS.
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
