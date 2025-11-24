from django.conf import settings
from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator


class NotificationChannel(models.TextChoices):
    """
    Enumeración de los canales por los que podemos enviar notificaciones.
    """
    EMAIL = "email", "Email"
    WHATSAPP = "whatsapp", "WhatsApp"
    TELEGRAM = "telegram", "Telegram"
    IN_APP = "in_app", "In-app"  # Notificaciones dentro de la propia web
    SMS = "sms", "SMS"  # Por si en el futuro quieres usar SMS


class NotificationType(models.TextChoices):
    """
    Clasificación lógica de la notificación según su finalidad.
    """
    SYSTEM = "system", "Sistema"  # Mensajes críticos del sistema (reset password, downtime de la web, etc.)
    TRANSACTIONAL = "transactional", "Transaccional"  # Pagos, devoluciones, confirmaciones de compra, etc.
    REMINDER = "reminder", "Recordatorio"  # Recordatorios de estudio, exámenes, etc.
    MARKETING = "marketing", "Marketing"  # Promos, lanzamientos de cursos
    AI_RECOMMENDATION = "ai_recommendation", "Recomendación IA"  # Mensajes generados por el motor de IA


class NotificationStatus(models.TextChoices):
    """
    Estado del ciclo de vida de una notificación concreta.
    """
    PENDING = "pending", "Pendiente"
    SCHEDULED = "scheduled", "Programada"
    SENT = "sent", "Enviada"
    FAILED = "failed", "Fallida"
    CANCELLED = "cancelled", "Cancelada"
    READ = "read", "Leída"  # Sólo aplica a in-app normalmente


class NotificationPriority(models.TextChoices):
    """
    Prioridad de la notificación (puede servir para colas de envío, orden, etc.).
    """
    LOW = "low", "Baja"
    NORMAL = "normal", "Normal"
    HIGH = "high", "Alta"
    CRITICAL = "critical", "Crítica"


class NotificationTemplate(models.Model):
    """
    Plantilla base reutilizable para notificaciones.
    Puedes tener plantillas para:
    - Confirmación de pago
    - Recordatorios de estudio
    - Mensajes de bienvenida
    - Recomendaciones personalizadas, etc.
    """

    # Nombre interno de la plantilla, para identificarla en el código o el panel admin
    name = models.CharField(
        max_length=255,
        help_text="Nombre interno de la plantilla (ej: 'payment_confirmation_student').",
    )

    # Código único para referenciar la plantilla desde el backend o el panel de IA
    code = models.CharField(
        max_length=100,
        unique=True,
        help_text="Código único de la plantilla (ej: 'PAYMENT_CONFIRMATION').",
    )

    # Canal al que está pensada esta plantilla (email, WhatsApp, etc.)
    channel = models.CharField(
        max_length=50,
        choices=NotificationChannel.choices,
        help_text="Canal principal para el que está diseñada esta plantilla.",
    )

    # Tipo lógico de notificación (transaccional, marketing, recordatorio, etc.)
    notification_type = models.CharField(
        max_length=50,
        choices=NotificationType.choices,
        default=NotificationType.TRANSACTIONAL,
        help_text="Tipo lógico de la notificación (transaccional, marketing, etc.).",
    )

    # Subject sólo aplica a emails, pero se puede dejar también para otros usos
    subject = models.CharField(
        max_length=255,
        blank=True,
        help_text="Asunto de la notificación (principalmente para email).",
    )

    # Cuerpo en texto plano, útil como fallback o para canales sin HTML
    body_text = models.TextField(
        blank=True,
        help_text="Cuerpo de la notificación en texto plano (permite placeholders).",
    )

    # Cuerpo en HTML, especialmente para emails bonitos
    body_html = models.TextField(
        blank=True,
        help_text="Cuerpo HTML de la notificación (permite placeholders tipo {{name}}).",
    )

    # JSON con metadatos de la plantilla: variables disponibles, ejemplos, etc.
    metadata = models.JSONField(
        blank=True,
        null=True,
        help_text=(
            "Metadatos extra (ej: {'placeholders': ['user_name', 'course_name'], "
            "'example_context': {...}})."
        ),
    )

    # Flag para activar/desactivar una plantilla sin borrarla del sistema
    is_active = models.BooleanField(
        default=True,
        help_text="Indica si la plantilla está activa y puede ser usada.",
    )

    # Quién creó la plantilla (opcional, puede ser un administrador)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_notification_templates",
        help_text="Usuario que creó esta plantilla (si aplica).",
    )

    # Quién la modificó por última vez (último editor)
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="updated_notification_templates",
        help_text="Usuario que modificó esta plantilla por última vez (si aplica).",
    )

    # Timestamps de auditoría
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha y hora de creación de la plantilla.",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Fecha y hora de la última actualización de la plantilla.",
    )

    class Meta:
        verbose_name = "Plantilla de notificación"
        verbose_name_plural = "Plantillas de notificación"
        ordering = ["code"]

    def __str__(self):
        # Representación legible de la plantilla
        return f"{self.code} ({self.channel})"


class Notification(models.Model):
    """
    Representa una notificación concreta a enviar o ya enviada
    a un usuario determinado (o a un destinatario externo).

    Ejemplos:
    - Email concreto de 'confirmación de compra' para el usuario X.
    - Mensaje de WhatsApp con recomendación de estudio de hoy.
    - Notificación in-app diciendo 'hoy tienes clase a las 19:00'.
    """

    # Usuario destinatario (siempre que exista en tu sistema).
    # Si quieres poder mandar a externos, puedes añadir campos extra más abajo.
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
        null=True,
        blank=True,
        help_text="Usuario destinatario de la notificación (puede ser null si es externo).",
    )

    # Plantilla usada como base (opcional, puede ser una notificación ad-hoc sin plantilla)
    template = models.ForeignKey(
        NotificationTemplate,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="notifications",
        help_text="Plantilla usada como base de esta notificación (si aplica).",
    )

    # Canal de envío (email, WhatsApp, etc.)
    channel = models.CharField(
        max_length=50,
        choices=NotificationChannel.choices,
        help_text="Canal de entrega de esta notificación.",
    )

    # Tipo lógico de la notificación (coherente con la plantilla si la hay)
    notification_type = models.CharField(
        max_length=50,
        choices=NotificationType.choices,
        default=NotificationType.TRANSACTIONAL,
        help_text="Tipo lógico de la notificación.",
    )

    # Prioridad de la notificación (puede servir para el orden de envío)
    priority = models.CharField(
        max_length=20,
        choices=NotificationPriority.choices,
        default=NotificationPriority.NORMAL,
        help_text="Prioridad de la notificación.",
    )

    # Datos del destinatario directo (útil incluso para usuarios internos por si cambia su email)
    to_address = models.CharField(
        max_length=255,
        blank=True,
        help_text=(
            "Dirección destino: email, teléfono o identificador del canal. "
            "Se rellena en el momento del envío para asegurar trazabilidad."
        ),
    )

    # Asunto final usado (para email principalmente)
    subject = models.CharField(
        max_length=255,
        blank=True,
        help_text="Asunto final que se envió o se enviará.",
    )

    # Cuerpo final en texto plano
    body_text = models.TextField(
        blank=True,
        help_text="Cuerpo en texto plano generado para esta notificación concreta.",
    )

    # Cuerpo final en HTML (para email o notificaciones ricas)
    body_html = models.TextField(
        blank=True,
        help_text="Cuerpo HTML generado para esta notificación concreta.",
    )

    # Estado actual de la notificación
    status = models.CharField(
        max_length=20,
        choices=NotificationStatus.choices,
        default=NotificationStatus.PENDING,
        help_text="Estado actual de la notificación.",
    )

    # Momento en el que se ha programado el envío (si es inmediato, puede ser null o ~= created_at)
    scheduled_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Fecha y hora programada para el envío (si aplica).",
    )

    # Momento en el que se realizó el primer intento de envío exitoso
    sent_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Fecha y hora en la que fue enviada con éxito.",
    )

    # Momento en el que el usuario ha leído la notificación (in-app)
    read_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Fecha y hora en la que el usuario leyó la notificación (principalmente in-app).",
    )

    # Texto de error genérico si el envío falló (para debugging rápido)
    error_message = models.TextField(
        blank=True,
        help_text="Mensaje de error si el envío falla (para diagnóstico rápido).",
    )

    # JSON libre para guardar contexto de IA, variables utilizadas, IDs externos (Stripe, etc.)
    context = models.JSONField(
        blank=True,
        null=True,
        help_text=(
            "Contexto usado para generar esta notificación (ej: {'course_id': 1, "
            "'ai_score': 0.87, 'exam_date': '2025-01-10'})."
        ),
    )

    # Referencia a campañas o grupos de envío (si luego creas un modelo NotificationCampaign)
    campaign_name = models.CharField(
        max_length=255,
        blank=True,
        help_text="Nombre de campaña o etiqueta de agrupación si aplica (ej: 'EXAM_REMINDER_JAN').",
    )

    # Timestamps básicos de auditoría
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha y hora de creación de la notificación.",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Fecha y hora de la última actualización de la notificación.",
    )

    class Meta:
        verbose_name = "Notificación"
        verbose_name_plural = "Notificaciones"
        indexes = [
            # Índice para buscar rápido las notificaciones de un usuario
            models.Index(fields=["user"], name="idx_notification_user"),
            # Índice para filtrar por estado
            models.Index(fields=["status"], name="idx_notification_status"),
            # Índice para planificar/consultar envíos programados
            models.Index(fields=["scheduled_at"], name="idx_notification_scheduled_at"),
            # Índice combinado para colas de envío
            models.Index(
                fields=["status", "priority", "scheduled_at"],
                name="idx_notification_queue",
            ),
        ]
        ordering = ["-created_at"]

    def __str__(self):
        # Representación legible de la notificación en admin y consultas
        return f"{self.get_notification_type_display()} -> {self.to_address or self.user_id} ({self.status})"

    def mark_as_read(self):
        """
        Método de conveniencia para marcar la notificación como leída.
        Útil para notificaciones in-app.
        """
        if self.status != NotificationStatus.READ:
            self.status = NotificationStatus.READ
            self.read_at = timezone.now()
            self.save(update_fields=["status", "read_at", "updated_at"])


class NotificationDeliveryAttempt(models.Model):
    """
    Registro de cada intento de entrega de una notificación.
    Sirve para auditar problemas con proveedores (WhatsApp, email, etc.) y
    para lógica de reintentos inteligentes.
    """

    # Notificación a la que pertenece este intento
    notification = models.ForeignKey(
        Notification,
        on_delete=models.CASCADE,
        related_name="delivery_attempts",
        help_text="Notificación a la que pertenece este intento de entrega.",
    )

    # Número de intento (1, 2, 3, etc.) para esa notificación
    attempt_number = models.PositiveIntegerField(
        default=1,
        help_text="Número de intento de entrega para esta notificación.",
    )

    # Estado solo para este intento concreto
    status = models.CharField(
        max_length=20,
        choices=NotificationStatus.choices,
        default=NotificationStatus.PENDING,
        help_text="Estado del intento concreto (pendiente, enviado, fallido...).",
    )

    # ID que devuelve el proveedor externo (por ejemplo, ID del mensaje en WhatsApp o en el ESP de email)
    provider_message_id = models.CharField(
        max_length=255,
        blank=True,
        help_text="ID del mensaje en el proveedor externo (si aplica).",
    )

    # Código de error devuelto por el proveedor (si falla)
    error_code = models.CharField(
        max_length=100,
        blank=True,
        help_text="Código de error devuelto por el proveedor (si aplica).",
    )

    # Mensaje de error más detallado
    error_message = models.TextField(
        blank=True,
        help_text="Mensaje de error detallado devuelto por el proveedor (si aplica).",
    )

    # Respuesta cruda del proveedor (JSON, texto, etc.) para análisis posterior
    raw_response = models.JSONField(
        blank=True,
        null=True,
        help_text="Respuesta completa del proveedor (JSON u otros datos estructurados).",
    )

    # Fecha y hora en la que se realizó este intento
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha y hora en la que se realizó este intento de envío.",
    )

    class Meta:
        verbose_name = "Intento de entrega"
        verbose_name_plural = "Intentos de entrega"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["notification"], name="idx_delivery_notification"),
        ]

    def __str__(self):
        return f"Intento {self.attempt_number} para notif {self.notification_id} ({self.status})"


class UserNotificationPreference(models.Model):
    """
    Preferencias de notificación de cada usuario.
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notification_preferences",
        help_text="Usuario al que pertenecen estas preferencias de notificación.",
    )

    # Toggle global para todas las notificaciones (excepto quizá las 100% críticas)
    allow_notifications = models.BooleanField(
        default=True,
        help_text=(
            "Si es False, el usuario no recibirá notificaciones (salvo quizá algunas "
            "críticas de sistema, según tu lógica)."
        ),
    )

    # Frecuencia de recomendaciones de estudio (IA, recordatorios, etc.)
    RECOMMENDATION_FREQUENCY_CHOICES = [
        ("daily", "Daily"),
        ("weekly", "Weekly"),
        ("never", "Never"),
    ]
    recommendation_frequency = models.CharField(
        max_length=20,
        choices=RECOMMENDATION_FREQUENCY_CHOICES,
        default="daily",
        help_text="Frecuencia con la que el usuario quiere recibir recomendaciones de estudio.",
    )

    # Canales permitidos
    allow_email = models.BooleanField(
        default=True,
        help_text="Indica si el usuario acepta recibir notificaciones por email.",
    )
    allow_whatsapp = models.BooleanField(
        default=False,
        help_text="Indica si el usuario acepta recibir notificaciones por WhatsApp.",
    )
    allow_in_app = models.BooleanField(
        default=True,
        help_text="Indica si el usuario acepta recibir notificaciones in-app.",
    )
    allow_sms = models.BooleanField(
        default=False,
        help_text="Indica si el usuario acepta recibir notificaciones por SMS.",
    )

    # Marketing
    allow_marketing = models.BooleanField(
        default=False,
        help_text=(
            "Indica si el usuario acepta recibir comunicaciones de marketing. "
            "Importante para cumplimiento de GDPR/LOPD."
        ),
    )

    max_non_transactional_per_day = models.PositiveIntegerField(
        default=3,
        validators=[MinValueValidator(0), MaxValueValidator(50)],
        help_text=(
            "Límite diario aproximado de notificaciones no transaccionales "
            "(recordatorios, IA, marketing suave)."
        ),
    )

    quiet_hours_start = models.TimeField(
        null=True,
        blank=True,
        help_text="Hora de inicio de 'horas de silencio' (no enviar notificaciones salvo críticas).",
    )
    quiet_hours_end = models.TimeField(
        null=True,
        blank=True,
        help_text="Hora de fin de 'horas de silencio'.",
    )

    timezone = models.CharField(
        max_length=100,
        blank=True,
        help_text="Zona horaria del usuario (ej: 'Europe/Madrid').",
    )

    advanced_preferences = models.JSONField(
        blank=True,
        null=True,
        help_text=(
            "Preferencias avanzadas por tipo/canal. Ejemplo: "
            "{'reminder': {'email': True, 'whatsapp': False}, "
            "'ai_recommendation': {'max_per_week': 5}}."
        ),
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Fecha y hora de la última actualización de preferencias.",
    )

    class Meta:
        verbose_name = "Preferencia de notificación de usuario"
        verbose_name_plural = "Preferencias de notificación de usuario"

    def __str__(self):
        return f"Notification preferences for {self.user}"


class NotificationEvent(models.Model):
    """
    Eventos relacionados con una notificación ya enviada:
    - Apertura de email
    - Clic en enlace
    - Respuesta en WhatsApp
    - Dismiss de una notificación in-app, etc.

    Esto es muy útil para analítica y para entrenar luego modelos de IA
    (qué tipo de mensajes generan más engagement, a qué hora, etc.).
    """

    # Tipos de eventos que puede registrar una notificación
    class EventType(models.TextChoices):
        OPENED = "opened", "Abierta"
        CLICKED = "clicked", "Clic en enlace"
        REPLIED = "replied", "Respondida"
        DISMISSED = "dismissed", "Descartada"
        BOUNCED = "bounced", "Rebotada"
        SPAM = "spam", "Marcada como spam"

    # Notificación a la que pertenece este evento
    notification = models.ForeignKey(
        Notification,
        on_delete=models.CASCADE,
        related_name="events",
        help_text="Notificación relacionada con este evento.",
    )

    # Tipo de evento
    event_type = models.CharField(
        max_length=50,
        choices=EventType.choices,
        help_text="Tipo de evento registrado.",
    )

    # Timestamp del evento
    occurred_at = models.DateTimeField(
        default=timezone.now,
        help_text="Fecha y hora en la que ocurrió el evento.",
    )

    # Metadatos extras del evento (ej: user_agent, IP, enlace clicado, etc.)
    metadata = models.JSONField(
        blank=True,
        null=True,
        help_text="Metadatos adicionales relacionados con el evento.",
    )

    class Meta:
        verbose_name = "Evento de notificación"
        verbose_name_plural = "Eventos de notificación"
        ordering = ["-occurred_at"]
        indexes = [
            models.Index(fields=["notification"], name="idx_event_notification"),
            models.Index(fields=["event_type"], name="idx_event_type"),
        ]

    def __str__(self):
        return f"{self.event_type} para notif {self.notification_id} en {self.occurred_at}"
