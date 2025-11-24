from django.shortcuts import render

# Importaciones extra para crear view de User. 
from django.contrib.auth.models import User
from rest_framework import generics
from .serializers import UserSerializer, NoteSerializer
from rest_framework.permissions import IsAuthenticated, AllowAny
from .models import Note

# Create your views here.
# Creamos la class-based view que nos permitirá crear users con el user form. 
class CreateUserView(generics.CreateAPIView): # Esta es una view generica built into Django que nos permite crear nuevos users/objetos.
    # Parámetros que necesitamos declarar:
    queryset = User.objects.all() # Antes de crear un nuevo user miramos dentro de todo el set de users para que no se repita.
    serializer_class = UserSerializer # UserSerializer (definido en en serializers.py) indiuca los datos que necesitamos para la creación del user. 
    permission_classes = [AllowAny] # Indicamos quien puede realizar esta accion. 

# Creamos la view para crear una nueva nota: 
class NoteListCreate(generics.ListCreateAPIView): # Esta es una view generica built into Django que nos permite crear nuevos users/objetos.
    # Usamos ListCreateAPIView en lugar de CreateAPIView para también listar las notas ya creadas por el usuario
    serializer_class = NoteSerializer
    permission_classes = [IsAuthenticated] # Ahora el usuario debe estar authenticated para crear la nota. 

    def get_queryset(self): # Método que implmenta en primer lugar el request de todas las notas del usuario
        user = self.request.user # Esto nos da nuestro user object; el cual podemos usar en la linea siguiente para filtrar las notas. 
        return Note.objects.filter(author = user)
    
    def perform_create(self, serializer): # Método que implmenta la creación de una nueva nota.
        if serializer.is_valid(): # Si NoteSerializer determina que la data empleada es válida, ...
            serializer.save(author = self.request.user) # ... Guardamos el serializador y esto creará la nueva nota.
        else:
            print(serializer.errors)

# View para eliminar una nota: 
class NoteDelete(generics.DestroyAPIView):
    serializer_class = NoteSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return Note.objects.filter(author = user)
    

