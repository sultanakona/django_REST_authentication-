
from django.contrib import admin
from django.urls import include, path
from rest_framework_simplejwt.views import TokenRefreshView
from autho.views import LoginView


urlpatterns = [
    path('admin/', admin.site.urls),
    path("", include("autho.urls")), 

    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
]
