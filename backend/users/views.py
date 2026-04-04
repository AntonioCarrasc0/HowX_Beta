from django.contrib.auth import get_user_model
from rest_framework import generics, permissions
from rest_framework.response import Response

from .serializers import RegisterSerializer, MeSerializer, UpdateProfileSerializer

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    """
    POST /api/users/register/
    Crea un nuevo usuario (el signal crea automáticamente PersonalProfile y AccountSettings).
    """
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class MeView(generics.RetrieveUpdateAPIView):
    """
    GET  /api/users/me/  → datos completos del usuario autenticado (perfil + roles)
    PATCH /api/users/me/ → actualiza nombre, bio, email, etc.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method in ("PATCH", "PUT"):
            return UpdateProfileSerializer
        return MeSerializer

    def get_object(self):
        return self.request.user
