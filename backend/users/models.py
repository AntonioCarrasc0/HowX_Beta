from django.db import models
from django.contrib.auth.models import User

# ----------------------------------------
# Modelo de rol (define lo que un usuario puede hacer)
# ----------------------------------------
class Role(models.Model):
    name = models.CharField(max_length=30, unique=True)  # Nombre del rol, único: 'student', 'tutor', etc.

    def __str__(self):
        return self.name  # Para mostrar el nombre directamente en admin o consola

# ----------------------------------------
# Perfil personal del usuario (información pública o editable)
# ----------------------------------------
class PersonalProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)  # Relación 1 a 1 con el usuario base de Django

    full_name = models.CharField(max_length=100, blank=True)  # Nombre completo opcional
    degree = models.CharField(max_length=100, blank=True)     # Carrera o estudios
    university = models.CharField(max_length=100, blank=True) # Universidad asociada
    bio = models.TextField(blank=True)                        # Biografía libre
    photo = models.ImageField(upload_to='profiles/', blank=True, null=True)  # Foto de perfil
    created_at = models.DateTimeField(auto_now_add=True)      # Fecha de creación automática

    def __str__(self):
        return self.full_name or self.user.username  # Muestra el nombre si existe, si no el username

# ----------------------------------------
# Configuración privada del usuario (preferencias internas y roles)
# ----------------------------------------
class AccountSettings(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        help_text="Relación 1 a 1 con el usuario."
    )
    roles = models.ManyToManyField(
        Role,
        help_text="Un usuario puede tener varios roles (student, teacher, admin, etc.)."
    )
    preferred_language = models.CharField(
        max_length=10,
        default='es',
        help_text="Idioma preferido de la plataforma (ej: 'es', 'en').",
    )
    dark_mode = models.BooleanField(
        default=False,
        help_text="Indica si el usuario prefiere modo oscuro en la interfaz.",
    )

    # Método útil para consultar si el usuario tiene un rol específico
    def has_role(self, role_name):
        return self.roles.filter(name=role_name).exists()

    def __str__(self):
        return f"Settings for {self.user.username}"
