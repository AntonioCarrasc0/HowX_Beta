# Creamos un serializer para transformar el objeto User en data con formato JSON que podamos emplear para la comunicación con otras aplicaciones.
from django.contrib.auth.models import User # Modelo de usuarios por defecto en Django
from rest_framework import serializers # Usada para convertir objetos de Django en JSON y viceversa
from .models import Note # Importamos el modelo Nota que hemos definido en models.py

# Definimos el serializador de datos de User
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User # El modelo de User esta predefinido en Django, por lo que vamos a valernos de este trabajo ya hecho por los desarrolladores.
        fields = ["id", "username", "password"] # Los trres campos de información que vamos a serializar cuando aceptemos un nuevo user o devolvamos un user. 
        extra_kwargs = {"password": {"write_only": True}} # Indicamos que aceptaremos la password cuando creemos el user, pero no devolverla cuando solicitemos datos del usuario al backend


    def create(self, validated_data): # Este método se ejecuta siempre en Django cuando haces serializer.save() después de validar los datos.
        # Validated_data es un diccionario que contiene los datos "username" y "password" pero previamente validados por serializers.ModelSerializer. 
        user = User.objects.create_user(**validated_data) # validated_data = diccionario de datos validados (por ejemplo {"username": "antonio", "password": "1234"}).
        # User.objects.create_user() es el método recomendado de Django para crear usuarios, porque:
        ## 1) Hashea automáticamente la contraseña (no la guarda en texto plano).
        ## 2) Configura valores por defecto (como is_active=True, etc.)
        return user
    
# Definimos el serializador de datos de Note
class NoteSerializer(serializers.ModelSerializer):
    class Meta: 
        model = Note
        fields = ["id", "title", "content", "created_at", "author"]
        extra_kwargs = {"author":{"read_only":True}} # Mostramos quien es el autor, pero no escribimos sobre este campo para no pisar datos. 

