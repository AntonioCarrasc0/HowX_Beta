from django.conf import settings
from django.db import models
from django.utils import timezone
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey


# ==========================
#  MIXINS / BASE MODELS
# ==========================

class TimeStampedModel(models.Model):
    """
    Clase base abstracta para añadir automáticamente campos de creación y actualización.
    La usaremos en casi todos los modelos de analytics.
    """
    # Fecha y hora en que se crea el registro
    created_at = models.DateTimeField(auto_now_add=True)
    # Fecha y hora de la última actualización del registro
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # Indicamos que esta clase es abstracta (no se creará una tabla para ella)
        abstract = True


# ==========================
#  CONSTANTES / CHOICES
# ==========================

class UserRoleSnapshot(models.TextChoices):
    """
    Representa el rol PRINCIPAL del usuario en el momento de calcular el KPI.
    No sirve para controlar permisos, solo para segmentar analíticas.
    """
    STUDENT = "student", "Student"
    INSTRUCTOR = "instructor", "Instructor"
    ORG_ADMIN = "org_admin", "Organization Admin"
    PARENT = "parent", "Parent / Tutor"
    DEVELOPER = "developer", "Developer"
    PLATFORM_ADMIN = "platform_admin", "Platform Admin"
    OTHER = "other", "Other / Unknown"


class PeriodType(models.TextChoices):
    """
    Tipo de periodo que resume el KPI: diario, semanal, mensual...
    Permite reusar el mismo modelo para distintos niveles de agregación.
    """
    DAILY = "daily", "Daily"
    WEEKLY = "weekly", "Weekly"
    MONTHLY = "monthly", "Monthly"


# ==========================
#  KPIs POR USUARIO
# ==========================

class UserKpiSnapshot(TimeStampedModel):
    """
    Snapshot de KPIs para un usuario concreto en un periodo (día, semana, mes).
    Se nutre de los datos crudos de activity, courses, payments, etc.
    Puedes usarlo tanto para estudiantes como para profesores, org_admin, etc.
    """

    # Usuario al que pertenecen estos KPIs
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,          # Referencia al modelo de usuario configurado en el proyecto
        on_delete=models.CASCADE,          # Si se borra el usuario, se borran sus snapshots
        related_name="analytics_kpis_user" # Nombre para acceder desde user.analytics_kpis_user.all()
    )

    # Rol principal del usuario en este snapshot (student, instructor, etc.)
    role = models.CharField(
        max_length=50,
        choices=UserRoleSnapshot.choices,
        default=UserRoleSnapshot.STUDENT,
        help_text="Rol principal del usuario en el momento del cálculo del KPI."
    )

    # Tipo de periodo (daily, weekly, monthly)
    period_type = models.CharField(
        max_length=20,
        choices=PeriodType.choices,
        default=PeriodType.DAILY,
        help_text="Tipo de periodo agregado (diario, semanal, mensual)."
    )

    # Fecha representativa del periodo.
    # - Para DAILY: el propio día.
    # - Para WEEKLY: por ejemplo el lunes de esa semana.
    # - Para MONTHLY: por ejemplo el día 1 de ese mes.
    period_start_date = models.DateField(
        help_text="Fecha de inicio del periodo agregado."
    )

    # Horas totales de estudio en el periodo (para estudiantes)
    total_study_time_seconds = models.PositiveIntegerField(
        default=0,
        help_text="Tiempo total de estudio del usuario en el periodo, en segundos."
    )

    # Número de sesiones activas de estudio
    active_sessions_count = models.PositiveIntegerField(
        default=0,
        help_text="Número de sesiones activas de estudio/uso en el periodo."
    )

    # Número de vídeos vistos (o iniciados)
    videos_started_count = models.PositiveIntegerField(
        default=0,
        help_text="Número de vídeos que el usuario ha empezado a reproducir en el periodo."
    )

    # Número de vídeos completados
    videos_completed_count = models.PositiveIntegerField(
        default=0,
        help_text="Número de vídeos que el usuario ha completado (ej: > 90%) en el periodo."
    )

    # Número de quizzes realizados
    quizzes_attempted_count = models.PositiveIntegerField(
        default=0,
        help_text="Número de quizzes/evaluaciones que el usuario ha intentado en el periodo."
    )

    # Número de quizzes aprobados
    quizzes_passed_count = models.PositiveIntegerField(
        default=0,
        help_text="Número de quizzes/evaluaciones aprobadas en el periodo."
    )

    # Progreso medio (0-100) en todos los cursos activos del usuario durante ese periodo
    avg_course_progress = models.FloatField(
        default=0.0,
        help_text="Progreso medio porcentual (0-100) en los cursos activos del usuario."
    )

    # Racha de días de estudio consecutivos (ej: 5 días seguidos usando la plataforma)
    streak_days = models.PositiveIntegerField(
        default=0,
        help_text="Racha de días consecutivos de estudio o actividad relevante."
    )

    # Métrica de "focus" o calidad de estudio (0-100) que podrías calcular con IA
    focus_score = models.FloatField(
        default=0.0,
        help_text="Puntuación de foco/calidad de estudio (0-100), calculada con tus métricas internas o IA."
    )

    # Diccionario JSON con breakdown por dispositivo (desktop, mobile, tablet, etc.)
    device_breakdown = models.JSONField(
        default=dict,
        blank=True,
        help_text="Uso por tipo de dispositivo (desktop, mobile, etc.) en el periodo."
    )

    # Campos extra flexibles para IA o datos que aún no tienes claros.
    # Ejemplo: features usados por tu modelo de recomendación.
    extra_metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Datos adicionales (features, flags, etc.) para análisis avanzado o IA."
    )

    class Meta:
        # Nombre legible en el admin de Django (singular)
        verbose_name = "User KPI Snapshot"
        # Nombre legible en el admin de Django (plural)
        verbose_name_plural = "User KPI Snapshots"
        # Orden por defecto: los snapshots más recientes primero
        ordering = ["-period_start_date", "-created_at"]
        # Restricción para evitar duplicados del mismo periodo para un mismo usuario y tipo de rol
        constraints = [
            models.UniqueConstraint(
                fields=["user", "role", "period_type", "period_start_date"],
                name="unique_user_kpi_per_period"
            )
        ]


# ==========================
#  KPIs POR CURSO
# ==========================

class CourseKpiSnapshot(TimeStampedModel):
    """
    Snapshot de KPIs a nivel de curso para un periodo.
    Ideal para analíticas de profesores, coordinadores de grado y organizaciones.
    """

    # Relación perezosa (string) hacia el modelo Course de la app courses
    course = models.ForeignKey(
        "courses.Course",               # String "app_label.ModelName" para evitar imports circulares
        on_delete=models.CASCADE,       # Si se borra el curso, se borran sus KPIs
        related_name="analytics_kpis_course"
    )

    # Tipo de periodo (daily, weekly, monthly)
    period_type = models.CharField(
        max_length=20,
        choices=PeriodType.choices,
        default=PeriodType.DAILY,
        help_text="Tipo de periodo agregado para el curso."
    )

    # Fecha de inicio del periodo
    period_start_date = models.DateField(
        help_text="Fecha de inicio del periodo para el curso."
    )

    # Número de usuarios nuevos inscritos en el periodo
    new_enrollments_count = models.PositiveIntegerField(
        default=0,
        help_text="Número de nuevas inscripciones al curso en el periodo."
    )

    # Número de usuarios activos (que han tenido alguna actividad en el curso)
    active_students_count = models.PositiveIntegerField(
        default=0,
        help_text="Número de estudiantes activos en el curso durante el periodo."
    )

    # Número de estudiantes que completan el curso en el periodo
    completions_count = models.PositiveIntegerField(
        default=0,
        help_text="Número de estudiantes que han completado el curso en el periodo."
    )

    # Progreso medio del curso (0-100) en ese periodo
    avg_progress = models.FloatField(
        default=0.0,
        help_text="Progreso medio porcentual (0-100) de los estudiantes en el curso durante el periodo."
    )

    # Puntuación media del curso (reviews), si tienes sistema de reseñas
    avg_rating = models.FloatField(
        default=0.0,
        help_text="Puntuación media del curso (ej: 0-5) en el periodo."
    )

    # Tiempo total de estudio invertido en el curso (suma de todos los estudiantes)
    total_study_time_seconds = models.PositiveIntegerField(
        default=0,
        help_text="Tiempo total de estudio invertido en el curso por todos los estudiantes (en segundos)."
    )

    # Ingresos generados por el curso en el periodo (solo si vendes cursos directamente)
    revenue_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Ingresos generados por el curso en el periodo (moneda principal de la plataforma)."
    )

    # Tasa de drop-off o abandono (ej: ratio de usuarios que no pasan de cierto punto)
    dropout_rate = models.FloatField(
        default=0.0,
        help_text="Porcentaje estimado de abandono en el periodo (0-100)."
    )

    # JSON opcional con breakdown por módulo, tema, etc.
    module_breakdown = models.JSONField(
        default=dict,
        blank=True,
        help_text="Desglose del rendimiento por módulos, temas u otras unidades didácticas."
    )

    class Meta:
        verbose_name = "Course KPI Snapshot"
        verbose_name_plural = "Course KPI Snapshots"
        ordering = ["-period_start_date", "-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["course", "period_type", "period_start_date"],
                name="unique_course_kpi_per_period"
            )
        ]


# ==========================
#  KPIs POR ORGANIZACIÓN
# ==========================

class OrganizationKpiSnapshot(TimeStampedModel):
    """
    KPIs agregados por organización/centro/empresa cliente.
    Útil para vender la plataforma como SaaS a universidades, academias o empresas.
    """

    # Relación perezosa a un modelo Organization de tu app correspondiente (ej: organizations.Organization)
    organization = models.ForeignKey(
        "users.Role",  # 🔴 ahora apunta al modelo Role de la app users
        on_delete=models.CASCADE,
        related_name="organization_kpi_snapshots",
        help_text="Rol que representa una 'organización' (ej: ETSII, Empresa X, etc.).",
    )

    # Tipo de periodo
    period_type = models.CharField(
        max_length=20,
        choices=PeriodType.choices,
        default=PeriodType.DAILY,
        help_text="Tipo de periodo agregado para la organización."
    )

    # Fecha de inicio del periodo
    period_start_date = models.DateField(
        help_text="Fecha de inicio del periodo para la organización."
    )

    # Número de usuarios totales de la organización en el periodo
    total_users_count = models.PositiveIntegerField(
        default=0,
        help_text="Número de usuarios de la organización (activos, alumnos, profesores, etc.)."
    )

    # Número de usuarios activos (que han hecho algo relevante) en el periodo
    active_users_count = models.PositiveIntegerField(
        default=0,
        help_text="Número de usuarios activos de la organización durante el periodo."
    )

    # Número de cursos asociados a esa organización
    courses_count = models.PositiveIntegerField(
        default=0,
        help_text="Número de cursos vinculados a esta organización en el periodo."
    )

    # Tiempo total de estudio de todos los usuarios de la organización
    total_study_time_seconds = models.PositiveIntegerField(
        default=0,
        help_text="Tiempo total de estudio de todos los usuarios de la organización (en segundos)."
    )

    # Ingresos generados por esta organización (si hay modelo de revenue compartido)
    revenue_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        help_text="Ingresos generados relacionados con esta organización durante el periodo."
    )

    # Churn o baja de alumnos (si aplicas a suscripciones)
    churn_rate = models.FloatField(
        default=0.0,
        help_text="Tasa de churn (0-100) de usuarios ligados a esta organización en el periodo."
    )

    # JSON con KPI adicionales propios de la organización
    extra_kpis = models.JSONField(
        default=dict,
        blank=True,
        help_text="Cualquier KPI adicional específico de la organización (customizable)."
    )

    class Meta:
        verbose_name = "Organization KPI Snapshot"
        verbose_name_plural = "Organization KPI Snapshots"
        ordering = ["-period_start_date", "-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "period_type", "period_start_date"],
                name="unique_org_kpi_per_period"
            )
        ]


# ==========================
#  ENGAGEMENT POR CONTENIDO
# ==========================

class ContentEngagementSnapshot(TimeStampedModel):
    """
    KPIs agregados a nivel de contenido específico: lección, vídeo, quiz, recurso, etc.
    Usa GenericForeignKey para poder apuntar a cualquier modelo de contenido.
    """

    # ContentType apunta al tipo de modelo (ej: Lesson, Video, Quiz...)
    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
        help_text="Tipo de contenido (ej: Lesson, Quiz, Video...)."
    )

    # ID del registro concreto de ese modelo
    object_id = models.PositiveIntegerField(
        help_text="ID del objeto de contenido específico."
    )

    # GenericForeignKey crea una relación dinámica a cualquier modelo
    content_object = GenericForeignKey("content_type", "object_id")

    # Tipo de periodo
    period_type = models.CharField(
        max_length=20,
        choices=PeriodType.choices,
        default=PeriodType.DAILY,
        help_text="Tipo de periodo agregado para este contenido."
    )

    # Fecha de inicio del periodo
    period_start_date = models.DateField(
        help_text="Fecha de inicio del periodo para este contenido."
    )

    # Número de usuarios únicos que han interactuado con este contenido
    unique_users_count = models.PositiveIntegerField(
        default=0,
        help_text="Número de usuarios únicos que han interactuado con este contenido en el periodo."
    )

    # Número de visualizaciones / intentos
    views_or_attempts_count = models.PositiveIntegerField(
        default=0,
        help_text="Número total de visualizaciones o intentos del contenido en el periodo."
    )

    # Número de finalizaciones (ej: completan el vídeo o el quiz)
    completions_count = models.PositiveIntegerField(
        default=0,
        help_text="Número de finalizaciones completas del contenido."
    )

    # Tasa de completado (0-100)
    completion_rate = models.FloatField(
        default=0.0,
        help_text="Porcentaje de usuarios que completan este contenido (0-100)."
    )

    # Tiempo total dedicado a este contenido
    total_time_spent_seconds = models.PositiveIntegerField(
        default=0,
        help_text="Tiempo total invertido en este contenido (en segundos)."
    )

    # Otros metadatos, por ejemplo cortes de abandono (drop-off points)
    extra_metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Datos de engagement adicionales (puntos de abandono, scroll depth, etc.)."
    )

    class Meta:
        verbose_name = "Content Engagement Snapshot"
        verbose_name_plural = "Content Engagement Snapshots"
        ordering = ["-period_start_date", "-created_at"]
        indexes = [
            models.Index(fields=["content_type", "object_id", "period_start_date"])
        ]


# ==========================
#  EXPERIMENTOS / A/B TESTING
# ==========================

class Experiment(TimeStampedModel):
    """
    Representa un experimento A/B o multivariante.
    Útil para developers/admins que quieran probar cambios en la plataforma.
    """

    # Nombre interno del experimento
    name = models.CharField(
        max_length=255,
        unique=True,
        help_text="Nombre interno único del experimento (ej: 'landing_variant_header')."
    )

    # Descripción legible del experimento
    description = models.TextField(
        blank=True,
        help_text="Descripción del objetivo y la hipótesis del experimento."
    )

    # Fecha de inicio del experimento
    start_date = models.DateTimeField(
        default=timezone.now,
        help_text="Fecha y hora de inicio del experimento."
    )

    # Fecha de finalización (opcional, mientras esté en curso puede ser null)
    end_date = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Fecha y hora de finalización del experimento (si aplica)."
    )

    # Flag para indicar si el experimento está activo
    is_active = models.BooleanField(
        default=True,
        help_text="Indica si el experimento sigue activo."
    )

    # Segmentación en JSON (ej: solo estudiantes de ingeniería, país = España, etc.)
    target_segment = models.JSONField(
        default=dict,
        blank=True,
        help_text="Segmentación a la que aplica el experimento (perfil, país, rol, etc.)."
    )

    class Meta:
        verbose_name = "Experiment"
        verbose_name_plural = "Experiments"


class ExperimentVariant(TimeStampedModel):
    """
    Variante dentro de un experimento: control, variante A, B, etc.
    """

    # Experimento al que pertenece esta variante
    experiment = models.ForeignKey(
        Experiment,
        on_delete=models.CASCADE,
        related_name="variants",
        help_text="Experimento al que pertenece esta variante."
    )

    # Nombre de la variante (ej: 'control', 'variant_a', 'variant_b')
    key = models.CharField(
        max_length=100,
        help_text="Identificador interno de la variante (ej: 'control', 'variant_a')."
    )

    # Descripción opcional de la variante
    description = models.TextField(
        blank=True,
        help_text="Descripción de la variante (qué cambio introduce)."
    )

    # Ratio de tráfico destinado a esta variante (0-1)
    traffic_allocation = models.FloatField(
        default=0.5,
        help_text="Porcentaje de tráfico (0-1) asignado a esta variante."
    )

    class Meta:
        verbose_name = "Experiment Variant"
        verbose_name_plural = "Experiment Variants"
        constraints = [
            models.UniqueConstraint(
                fields=["experiment", "key"],
                name="unique_variant_per_experiment"
            )
        ]


class ExperimentKpiSnapshot(TimeStampedModel):
    """
    KPIs por variante de experimento en un periodo.
    Aquí se reflejan métricas de conversión, engagement, etc.
    """

    # Variante a la que se refieren estos KPIs
    variant = models.ForeignKey(
        ExperimentVariant,
        on_delete=models.CASCADE,
        related_name="kpi_snapshots",
        help_text="Variante del experimento a la que pertenecen estos KPIs."
    )

    # Tipo de periodo
    period_type = models.CharField(
        max_length=20,
        choices=PeriodType.choices,
        default=PeriodType.DAILY,
        help_text="Tipo de periodo agregado."
    )

    # Fecha de inicio del periodo
    period_start_date = models.DateField(
        help_text="Fecha de inicio del periodo."
    )

    # Número de usuarios expuestos a la variante
    exposed_users_count = models.PositiveIntegerField(
        default=0,
        help_text="Número de usuarios expuestos a esta variante en el periodo."
    )

    # Número de usuarios que completan la acción objetivo (ej: compra, registro, completar curso)
    conversions_count = models.PositiveIntegerField(
        default=0,
        help_text="Número de conversiones para la acción objetivo del experimento."
    )

    # Tasa de conversión (0-100)
    conversion_rate = models.FloatField(
        default=0.0,
        help_text="Porcentaje de conversión (0-100) para esta variante."
    )

    # Cualquier otra métrica específica del experimento (ej: tiempo medio en página)
    extra_kpis = models.JSONField(
        default=dict,
        blank=True,
        help_text="KPIs adicionales específicos del experimento (tiempo medio, clicks, etc.)."
    )

    class Meta:
        verbose_name = "Experiment KPI Snapshot"
        verbose_name_plural = "Experiment KPI Snapshots"
        ordering = ["-period_start_date", "-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["variant", "period_type", "period_start_date"],
                name="unique_experiment_kpi_per_period"
            )
        ]


# ==========================
#  KPIs GLOBALES PLATAFORMA
# ==========================

class GlobalKpiSnapshot(TimeStampedModel):
    """
    KPIs globales de la plataforma para admins y owners:
    usuarios totales, activos, MRR, etc.
    """

    # Tipo de periodo
    period_type = models.CharField(
        max_length=20,
        choices=PeriodType.choices,
        default=PeriodType.DAILY,
        help_text="Tipo de periodo agregado."
    )

    # Fecha de inicio del periodo
    period_start_date = models.DateField(
        help_text="Fecha de inicio del periodo global."
    )

    # Número total de usuarios registrados
    total_users_count = models.PositiveIntegerField(
        default=0,
        help_text="Número total de usuarios de la plataforma."
    )

    # Número de usuarios activos en el periodo
    active_users_count = models.PositiveIntegerField(
        default=0,
        help_text="Número de usuarios activos en el periodo."
    )

    # Número total de cursos en la plataforma
    total_courses_count = models.PositiveIntegerField(
        default=0,
        help_text="Número total de cursos disponibles en la plataforma."
    )

    # Ingreso mensual recurrente estimado (MRR) si usas suscripción
    mrr_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        help_text="Monthly Recurring Revenue (MRR) estimado para el periodo (si aplica)."
    )

    # Ingreso total en el periodo (ventas de cursos, suscripciones, etc.)
    revenue_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        help_text="Ingresos totales en el periodo."
    )

    # Tasa de churn global (0-100)
    churn_rate = models.FloatField(
        default=0.0,
        help_text="Tasa global de churn (0-100) de la plataforma."
    )

    # JSON con KPIs adicionales para admins / owners
    extra_kpis = models.JSONField(
        default=dict,
        blank=True,
        help_text="Cualquier KPI adicional global que quieras almacenar."
    )

    class Meta:
        verbose_name = "Global KPI Snapshot"
        verbose_name_plural = "Global KPI Snapshots"
        ordering = ["-period_start_date", "-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["period_type", "period_start_date"],
                name="unique_global_kpi_per_period"
            )
        ]
