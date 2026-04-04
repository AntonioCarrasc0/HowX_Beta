from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import PersonalProfile, AccountSettings

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ["id", "username", "email", "password"]

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User.objects.create_user(password=password, **validated_data)
        return user


class PersonalProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = PersonalProfile
        fields = ["full_name", "degree", "university", "bio", "photo"]


class MeSerializer(serializers.ModelSerializer):
    """
    Serializer completo para GET /api/users/me/
    Devuelve datos del usuario + perfil + roles.
    """
    profile = serializers.SerializerMethodField()
    roles = serializers.SerializerMethodField()
    dark_mode = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["id", "username", "email", "is_staff", "profile", "roles", "dark_mode"]

    def get_profile(self, user):
        profile = getattr(user, "personalprofile", None)
        if profile is None:
            return {"full_name": "", "degree": "", "university": "", "bio": "", "photo": None}
        return PersonalProfileSerializer(profile, context=self.context).data

    def get_roles(self, user):
        settings = getattr(user, "accountsettings", None)
        if settings is None:
            return ["student"]
        return list(settings.roles.values_list("name", flat=True))

    def get_dark_mode(self, user):
        settings = getattr(user, "accountsettings", None)
        return settings.dark_mode if settings else False


class UpdateProfileSerializer(serializers.ModelSerializer):
    """
    Serializer para PATCH /api/users/me/ — actualiza perfil personal.
    """
    full_name = serializers.CharField(source="personalprofile.full_name", required=False)
    bio = serializers.CharField(source="personalprofile.bio", required=False, allow_blank=True)
    degree = serializers.CharField(source="personalprofile.degree", required=False, allow_blank=True)
    university = serializers.CharField(source="personalprofile.university", required=False, allow_blank=True)

    class Meta:
        model = User
        fields = ["email", "full_name", "bio", "degree", "university"]

    def update(self, instance, validated_data):
        profile_data = validated_data.pop("personalprofile", {})
        instance.email = validated_data.get("email", instance.email)
        instance.save()

        profile, _ = PersonalProfile.objects.get_or_create(user=instance)
        for attr, value in profile_data.items():
            setattr(profile, attr, value)
        profile.save()
        return instance
