from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Note(models.Model):
    title = models.CharField(max_length=100)
    content = models.TextField() # No limitamos longitud max o min. 
    created_at = models.DateTimeField(auto_now_add=True) # TimeStamp. auto_now_add simplemente añade el momento, pero no pasa de vuelta ningúnm valor.
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notes") # En caso de eliminar el User, eliminar todas sus notas tmbn. 
        # Usamos ForeingKey porque vamos a emplear este campo para linkear la nota a un objeto de tipo User.  
        # on_delete=models.CASCADE nos indica que en caso de eliminar el User de la base de datos, también se eliminarán sus notas. 
        # related_name="notes" esto nos indica qué nuevo campo queremos añadir al modelo de usuario que teníamos previamente para referenciar sus notas. 
        # Ahora, por tanto, podremos acceder a User.notes para obtener todas las notas creadas por el usuario

    def __str__(self):
        return self.title








