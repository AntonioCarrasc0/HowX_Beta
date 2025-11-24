from django.db import models
from products.models import Product

# ----------------------------------------
# Modelo principal: información estructural del curso
# ----------------------------------------
class Course(models.Model):
    # Enlace directo al producto correspondiente (solo productos de tipo 'course')
    product = models.OneToOneField(
        Product,
        on_delete=models.CASCADE,
        limit_choices_to={'type': 'course'},
        related_name='course'
    )

    # Modalidad de entrega
    MODALITY_CHOICES = [
        ('online', 'Online'),
        ('live', 'Live Streaming'),
        ('in_person', 'In Person'),
        ('hybrid', 'Hybrid'),
    ]
    modality = models.CharField(max_length=20, choices=MODALITY_CHOICES)

    # Fechas opcionales para cursos estructurados temporalmente
    start_date = models.DateField(blank=True, null=True)
    end_date = models.DateField(blank=True, null=True)

    # Información específica según la modalidad
    location = models.CharField(max_length=255, blank=True)  # Solo si es presencial
    streaming_link = models.URLField(blank=True)  # Solo si es en vivo

    # Configuraciones adicionales
    has_certificate = models.BooleanField(default=True)
    requires_approval = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.product.title

# ----------------------------------------
# Sección o bloque temático dentro de un curso
# ----------------------------------------
class Section(models.Model):
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='sections'
    )
    title = models.CharField(max_length=200)  # Nombre del bloque: "Introducción", "Módulo 2", etc.
    description = models.TextField(blank=True)  # Descripción opcional del bloque
    order = models.PositiveIntegerField(default=0)  # Para ordenar los bloques dentro del curso

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.course.product.title} - {self.title}"

# ----------------------------------------
# Lecciones individuales dentro de una sección
# ----------------------------------------
class LessonType(models.TextChoices):
    VIDEO = "video", "Vídeo"
    QUIZ = "quiz", "Quiz"
    READING = "reading", "Lectura"

class Lesson(models.Model):
    section = models.ForeignKey(
        Section,
        on_delete=models.CASCADE,
        related_name='lessons'
    )

    title = models.CharField(max_length=200)  # Título de la lección
    order = models.PositiveIntegerField(default=0)  # Orden de aparición dentro del bloque

    video_url = models.URLField(blank=True, null=True)  # Enlace a Bunny, YouTube, Vimeo...
    content = models.TextField(blank=True)  # Texto o HTML explicativo
    downloadable_file = models.FileField(upload_to='lesson_files/', blank=True, null=True)  # Archivos descargables

    is_preview = models.BooleanField(default=False)  # ¿Visible sin haber comprado?
    is_mandatory = models.BooleanField(default=True)  # ¿Obligatoria para completar el curso?

    created_at = models.DateTimeField(auto_now_add=True)

    importance_score = models.PositiveIntegerField(default=0)  # Importancia, del 1 al 5 del contenido de la lección.
    lesson_type = models.CharField(
        max_length=20,
        choices=LessonType.choices,
        default=LessonType.VIDEO,  # 🔴 IMPORTANTE: da un default
    ) # Campo para indicar si se trata de teoría, problema, test, etc.

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.section.title} - {self.title}"

# ----------------------------------------
# Recursos generales del curso (no ligados a una lección)
# ----------------------------------------
class CourseResource(models.Model):
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='resources'
    )

    name = models.CharField(max_length=100)  # Nombre del recurso (ej: "Calendario", "Guía PDF")
    file = models.FileField(upload_to='course_resources/')  # Archivo adjunto
    description = models.TextField(blank=True)  # Texto explicativo opcional

    is_visible_to_students = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.course.product.title} - {self.name}"
