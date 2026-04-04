from django.db import models
from django.conf import settings
from products.models import Product


class Course(models.Model):
    product = models.OneToOneField(
        Product,
        on_delete=models.CASCADE,
        limit_choices_to={'type': 'course'},
        related_name='course'
    )

    MODALITY_CHOICES = [
        ('online', 'Online'),
        ('live', 'Live Streaming'),
        ('in_person', 'In Person'),
        ('hybrid', 'Hybrid'),
    ]
    modality = models.CharField(max_length=20, choices=MODALITY_CHOICES)

    subtitle  = models.CharField(max_length=300, blank=True)
    instructor = models.CharField(max_length=150, blank=True)
    color     = models.CharField(max_length=7, default='#4A6CF7')  # hex, e.g. "#4A6CF7"

    start_date = models.DateField(blank=True, null=True)
    end_date   = models.DateField(blank=True, null=True)

    location       = models.CharField(max_length=255, blank=True)
    streaming_link = models.URLField(blank=True)

    has_certificate   = models.BooleanField(default=True)
    requires_approval = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.product.title


class Section(models.Model):
    course      = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='sections')
    title       = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    order       = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.course.product.title} - {self.title}"


class LessonType(models.TextChoices):
    VIDEO   = "video",   "Vídeo"
    QUIZ    = "quiz",    "Quiz"
    READING = "reading", "Lectura"


class Lesson(models.Model):
    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name='lessons')

    title   = models.CharField(max_length=200)
    order   = models.PositiveIntegerField(default=0)

    lesson_type      = models.CharField(max_length=20, choices=LessonType.choices, default=LessonType.VIDEO)
    duration_minutes = models.PositiveIntegerField(default=0)

    video_url          = models.URLField(blank=True, null=True)
    bunny_library_id   = models.CharField(max_length=50, blank=True)
    bunny_video_id     = models.CharField(max_length=100, blank=True)

    content            = models.TextField(blank=True)
    downloadable_file  = models.FileField(upload_to='lesson_files/', blank=True, null=True)

    is_preview   = models.BooleanField(default=False)
    is_mandatory = models.BooleanField(default=True)

    importance_score = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.section.title} - {self.title}"


class CourseResource(models.Model):
    course      = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='resources')
    name        = models.CharField(max_length=100)
    file        = models.FileField(upload_to='course_resources/')
    description = models.TextField(blank=True)
    is_visible_to_students = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.course.product.title} - {self.name}"


class Enrollment(models.Model):
    user        = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='enrollments')
    course      = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'course')

    def __str__(self):
        return f"{self.user.username} → {self.course.product.title}"


class LessonProgress(models.Model):
    user         = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='lesson_progress')
    lesson       = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='progress')
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'lesson')

    def __str__(self):
        return f"{self.user.username} ✓ {self.lesson.title}"


class ScheduledEvent(models.Model):
    EVENT_TYPE_CHOICES = [
        ('class',    'Clase'),
        ('tutoring', 'Tutoría'),
        ('quiz',     'Quiz'),
        ('delivery', 'Entrega'),
        ('other',    'Otro'),
    ]
    EVENT_COLORS = {
        'class':    '#4A6CF7',
        'tutoring': '#10b981',
        'quiz':     '#f59e0b',
        'delivery': '#ef4444',
        'other':    '#8b5cf6',
    }

    user        = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='scheduled_events')
    title       = models.CharField(max_length=200)
    date        = models.DateField()
    time        = models.TimeField(null=True, blank=True)
    event_type  = models.CharField(max_length=20, choices=EVENT_TYPE_CHOICES, default='class')
    color       = models.CharField(max_length=7, default='#4A6CF7')
    description = models.TextField(blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['date', 'time']

    def save(self, *args, **kwargs):
        # Auto-assign color from type unless manually overridden
        if not self.pk:
            self.color = self.EVENT_COLORS.get(self.event_type, '#4A6CF7')
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} ({self.date})"
