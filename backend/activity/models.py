from django.db import models  # Importamos el módulo principal de modelos de Django
from django.contrib.auth import get_user_model  # Importamos una función para obtener el modelo de usuario activo en el proyecto


# Obtenemos el modelo de usuario definido en el proyecto (puede ser el User por defecto o uno custom)
User = get_user_model()


class ActivitySession(models.Model):
    """
    Representa una sesión de navegación de un usuario (logado o anónimo) en la web.
    Sirve como contenedor para agrupar todos los eventos que ocurren durante una visita.
    """

    # Identificador opcional lato sensu de sesión (por ejemplo, el session_id de Django o un token que le pases desde el frontend)
    session_key = models.CharField(
        max_length=128,  # Limitamos el tamaño para evitar cadenas excesivamente largas
        blank=True,      # Permitimos que esté vacío en la base de datos
        null=True,       # Permitimos valor NULL si no tenemos la info
        help_text="Identificador de sesión (por ejemplo, sessionid de Django o token generado en el frontend).",
    )

    # Identificador anónimo del dispositivo/navegador (por ejemplo, un UUID guardado en localStorage)
    anonymous_id = models.CharField(
        max_length=64,   # Espacio suficiente para un UUID o similar
        blank=True,
        null=True,
        help_text="ID anónimo que identifica el navegador/dispositivo cuando el usuario no está logado.",
    )

    # Relación con el usuario logado (si está autenticado). Si se borra el usuario, mantenemos el registro de sesión.
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,        # Si se elimina el usuario, dejamos la referencia a NULL
        null=True,
        blank=True,
        related_name="activity_sessions",  # Nombre para acceder desde User -> user.activity_sessions.all()
        help_text="Usuario autenticado asociado a la sesión, si lo hubiera.",
    )

    # IP del usuario. Idealmente almacenar HASH de la IP para cumplir mejor con privacidad.
    ip_address_hashed = models.CharField(
        max_length=64,   # Espacio para un hash tipo SHA256 recortado
        blank=True,
        null=True,
        help_text="IP del usuario en formato hash (no almacenar la IP en texto plano por privacidad/GDPR).",
    )

    # User-Agent completo del navegador (para reconstruir tipo de dispositivo, navegador, etc. si hace falta)
    user_agent = models.TextField(
        blank=True,
        help_text="User-Agent del navegador completo (cadena enviada por el cliente).",
    )

    # Tipo de dispositivo detectado (desktop, mobile, tablet, bot, etc.)
    device_type = models.CharField(
        max_length=32,
        blank=True,
        help_text="Tipo de dispositivo (desktop, mobile, tablet, bot, etc.).",
    )

    # Sistema operativo detectado (ej: Windows, macOS, iOS, Android...)
    os_name = models.CharField(
        max_length=64,
        blank=True,
        help_text="Nombre del sistema operativo (Windows, macOS, Android, iOS, etc.).",
    )

    # Versión del sistema operativo
    os_version = models.CharField(
        max_length=64,
        blank=True,
        help_text="Versión del sistema operativo (ej: 10, 11, Ventura, etc.).",
    )

    # Navegador detectado (Chrome, Safari, Firefox, etc.)
    browser_name = models.CharField(
        max_length=64,
        blank=True,
        help_text="Nombre del navegador (Chrome, Safari, Firefox, Edge, etc.).",
    )

    # Versión del navegador
    browser_version = models.CharField(
        max_length=64,
        blank=True,
        help_text="Versión del navegador.",
    )

    # Lengua configurada en el navegador (ej: es-ES, en-GB, etc.)
    locale = models.CharField(
        max_length=16,
        blank=True,
        help_text="Código de idioma/localización del navegador (ej: es-ES).",
    )

    # Zona horaria detectada en el cliente (ej: Europe/Madrid)
    client_timezone = models.CharField(
        max_length=64,
        blank=True,
        help_text="Zona horaria del cliente (ej: Europe/Madrid) obtenida desde el frontend.",
    )

    # URL de referencia desde la que llega la sesión (ej: Google, redes sociales, otra página interna, etc.)
    referrer = models.URLField(
        max_length=1024,
        blank=True,
        help_text="URL de la que viene el usuario al inicio de la sesión.",
    )

    # Dominio de referencia simplificado (ej: google.com, instagram.com, etc.)
    referrer_domain = models.CharField(
        max_length=255,
        blank=True,
        help_text="Dominio simplificado del referrer (ejemplo: google.com).",
    )

    # Campos UTM para campañas de marketing y atribución
    utm_source = models.CharField(
        max_length=255,
        blank=True,
        help_text="Parámetro UTM Source de la sesión, si existe.",
    )
    utm_medium = models.CharField(
        max_length=255,
        blank=True,
        help_text="Parámetro UTM Medium de la sesión, si existe.",
    )
    utm_campaign = models.CharField(
        max_length=255,
        blank=True,
        help_text="Parámetro UTM Campaign de la sesión, si existe.",
    )
    utm_term = models.CharField(
        max_length=255,
        blank=True,
        help_text="Parámetro UTM Term de la sesión, si existe.",
    )
    utm_content = models.CharField(
        max_length=255,
        blank=True,
        help_text="Parámetro UTM Content de la sesión, si existe.",
    )

    # Marca temporal de inicio de la sesión
    started_at = models.DateTimeField(
        auto_now_add=True,  # Se establece automáticamente al crear el registro
        help_text="Instante en que se detecta el inicio de la sesión.",
    )

    # Marca temporal del último evento registrado en esta sesión
    last_seen_at = models.DateTimeField(
        auto_now=True,  # Se actualiza automáticamente cada vez que se guarda el modelo
        help_text="Instante en que la sesión registró actividad por última vez.",
    )

    # Marca temporal opcional de cierre de sesión (cuando decides marcarla como terminada)
    ended_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Instante en que se considera que la sesión terminó (opcional, puedes marcarlo tú).",
    )

    # Flag para identificar sesiones sospechosas de bot / scraping, etc.
    is_bot = models.BooleanField(
        default=False,
        help_text="Indica si la sesión parece ser de un bot (por heurísticas que definas).",
    )

    # Campo genérico para metadatos adicionales de la sesión en formato JSON
    metadata = models.JSONField(
        blank=True,
        null=True,
        help_text="Metadatos arbitrarios de la sesión (objeto JSON: por ejemplo, resoluciones usadas, info extra, etc.).",
    )

    def __str__(self):
        """
        Representación legible de la sesión, útil en el admin y en logs.
        """
        # Mostramos el usuario si existe, si no, el anonymous_id o el session_key.
        user_repr = self.user if self.user else self.anonymous_id or self.session_key or "Unknown"
        return f"Session {self.id} - {user_repr}"


class ActivityEvent(models.Model):
    """
    Evento genérico que representa cualquier acción que sucede en la web:
    - vistas de página
    - clics
    - scroll
    - reproducción de vídeo
    - envíos de formularios
    - login/logout
    - interacciones con recomendaciones
    - errores, etc.
    """

    # Tipos básicos de evento. Puedes ampliar esta lista según tus necesidades.
    EVENT_TYPE_PAGE_VIEW = "page_view"
    EVENT_TYPE_CLICK = "click"
    EVENT_TYPE_SCROLL = "scroll"
    EVENT_TYPE_FORM_SUBMIT = "form_submit"
    EVENT_TYPE_VIDEO = "video"
    EVENT_TYPE_AUTH = "auth"
    EVENT_TYPE_SEARCH = "search"
    EVENT_TYPE_RECOMMENDATION = "recommendation"
    EVENT_TYPE_ERROR = "error"
    EVENT_TYPE_API = "api"
    EVENT_TYPE_NOTIFICATION = "notification"

    # Tupla de opciones para el campo event_type (para limitar los valores y facilitar análisis)
    EVENT_TYPE_CHOICES = [
        (EVENT_TYPE_PAGE_VIEW, "Page View"),
        (EVENT_TYPE_CLICK, "Click"),
        (EVENT_TYPE_SCROLL, "Scroll"),
        (EVENT_TYPE_FORM_SUBMIT, "Form Submit"),
        (EVENT_TYPE_VIDEO, "Video Interaction"),
        (EVENT_TYPE_AUTH, "Authentication"),
        (EVENT_TYPE_SEARCH, "Search"),
        (EVENT_TYPE_RECOMMENDATION, "Recommendation"),
        (EVENT_TYPE_ERROR, "Error"),
        (EVENT_TYPE_API, "API Call"),
        (EVENT_TYPE_NOTIFICATION, "Notification"),
    ]

    # Relación con la sesión a la que pertenece el evento
    session = models.ForeignKey(
        ActivitySession,
        on_delete=models.CASCADE,   # Si se borra la sesión, borramos todos sus eventos
        related_name="events",      # Permite session.events.all()
        help_text="Sesión a la que pertenece este evento.",
    )

    # Duplicamos el usuario para facilitar queries directas por usuario sin tener que hacer join por sesión
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="activity_events",
        help_text="Usuario asociado al evento (si estaba autenticado).",
    )

    # Tipo de evento (page_view, click, etc.)
    event_type = models.CharField(
        max_length=32,
        choices=EVENT_TYPE_CHOICES,  # Limitamos a las opciones definidas arriba
        help_text="Tipo principal de evento (page_view, click, scroll, etc.).",
    )

    # Nombre específico del evento (ej: 'course_viewed', 'video_play', 'add_to_cart')
    name = models.CharField(
        max_length=128,
        blank=True,
        help_text="Nombre específico del evento para análisis más granular (ej: 'course_viewed').",
    )

    # Momento exacto en que ocurrió el evento
    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True,  # Muy útil para filtrar y ordenar por tiempo en análisis
        help_text="Instante en que ocurrió el evento.",
    )

    # URL absoluta de la página en la que ocurre el evento
    url = models.URLField(
        max_length=1024,
        blank=True,
        help_text="URL completa de la página donde ocurrió el evento.",
    )

    # Path de la URL dentro de tu sitio (ej: /courses/1/)
    path = models.CharField(
        max_length=512,
        blank=True,
        help_text="Path de la URL (parte después del dominio) donde ocurrió el evento.",
    )

    # Título de la página (por ejemplo, el contenido del <title> de la pestaña)
    page_title = models.CharField(
        max_length=512,
        blank=True,
        help_text="Título de la página en el momento del evento.",
    )

    # Referrer en el momento del evento (puede variar dentro de una misma sesión)
    referrer = models.URLField(
        max_length=1024,
        blank=True,
        help_text="URL desde la que el usuario llegó a esta página concreta.",
    )

    # Método HTTP (GET, POST, etc.), si aplica para este evento
    http_method = models.CharField(
        max_length=16,
        blank=True,
        help_text="Método HTTP relacionado con el evento (GET, POST, etc.), si aplica.",
    )

    # Código de estado HTTP devuelto (200, 404, 500...), útil para detectar errores
    http_status_code = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Código de estado HTTP asociado (si aplica), útil para monitorizar errores.",
    )

    # Información del elemento con el que se interactúa (para eventos tipo click, etc.)

    element_id = models.CharField(
        max_length=255,
        blank=True,
        help_text="ID del elemento HTML con el que se interactúa (ej: 'cta-button').",
    )

    element_classes = models.CharField(
        max_length=512,
        blank=True,
        help_text="Clases del elemento HTML (ej: 'btn btn-primary').",
    )

    element_tag = models.CharField(
        max_length=64,
        blank=True,
        help_text="Etiqueta HTML del elemento (ej: 'button', 'a', 'input').",
    )

    element_text = models.TextField(
        blank=True,
        help_text="Texto visible del elemento con el que se interactúa (ej: texto de un botón).",
    )

    # Coordenadas del clic dentro de la ventana (para mapas de calor, etc.)
    click_x = models.FloatField(
        null=True,
        blank=True,
        help_text="Coordenada X del clic relativa a la ventana del navegador (en píxeles).",
    )

    click_y = models.FloatField(
        null=True,
        blank=True,
        help_text="Coordenada Y del clic relativa a la ventana del navegador (en píxeles).",
    )

    # Tamaño de la ventana en el momento del evento (para normalizar mapas de calor)
    viewport_width = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Ancho de la ventana del navegador en píxeles en el momento del evento.",
    )

    viewport_height = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Alto de la ventana del navegador en píxeles en el momento del evento.",
    )

    # Para eventos de scroll: profundidad de scroll en píxeles
    scroll_position = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Posición de scroll vertical en píxeles (desde arriba).",
    )

    # Porcentaje de scroll sobre la página (0 a 100)
    scroll_percentage = models.FloatField(
        null=True,
        blank=True,
        help_text="Porcentaje de scroll sobre la altura total del documento (0-100).",
    )

    # Duración aproximada asociada al evento (ms). Ej: tiempo que el usuario estuvo en la página hasta salir.
    duration_ms = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Duración asociada al evento en milisegundos (por ejemplo, tiempo en página).",
    )

    # Flag para marcar eventos críticos (útil para dashboards o alertas)
    is_important = models.BooleanField(
        default=False,
        help_text="Marca si este evento es especialmente importante (para alertas o análisis específicos).",
    )

    # Flag para marcar eventos de test (por ejemplo, de QA, pruebas internas, etc.)
    is_test_data = models.BooleanField(
        default=False,
        help_text="Marca si el evento procede de entornos de prueba o usuarios internos.",
    )

    # Campo JSON para guardar cualquier payload extra específico del evento
    # Por ejemplo:
    #   - Para búsquedas: { "query": "elasticidad y resistencia", "filters": {...} }
    #   - Para formularios: { "form_name": "signup", "fields": {...} }
    #   - Para errores JS: { "message": "...", "stack": "...", "line": 23 }
    
    metadata = models.JSONField(
        blank=True,
        null=True,
        help_text="Datos adicionales específicos del evento en formato JSON.",
    )

    def __str__(self):
        """
        Representación legible del evento, útil en el admin.
        """
        # Creamos una descripción corta con el tipo y el path
        return f"{self.event_type} - {self.path or self.url or 'no-url'} ({self.created_at})"


class VideoPlaybackEvent(models.Model):
    """
    Eventos específicos de reproducción de vídeo (ej: vídeos alojados en Bunny.net):
    play, pause, seek, completar vídeo, cambio de velocidad, etc.
    Se separa en un modelo distinto para facilitar análisis detallado de consumo de vídeo.
    """

    # Relación con el evento genérico (podrás enlazarlo a un ActivityEvent de tipo 'video')
    activity_event = models.OneToOneField(
        ActivityEvent,
        on_delete=models.CASCADE,  # Si se borra el evento base, se borra este también
        related_name="video_playback",  # Permite event.video_playback
        help_text="Evento base de actividad asociado a esta interacción de vídeo.",
    )

    # Identificador del vídeo en tu sistema (por ejemplo, ID de Bunny o ID interno del curso/lección)
    video_id = models.CharField(
        max_length=255,
        help_text="Identificador del vídeo (ID de Bunny, ID de lección, etc.).",
    )

    # Acción concreta sobre el vídeo: play, pause, seek, complete, etc.
    action = models.CharField(
        max_length=32,
        help_text="Acción realizada sobre el vídeo (play, pause, seek, complete, etc.).",
    )

    # Posición del vídeo en segundos en el momento de la acción
    position_seconds = models.FloatField(
        help_text="Posición temporal del vídeo (en segundos) cuando se produce la acción.",
    )

    # Duración total del vídeo en segundos (para calcular porcentaje visto)
    video_duration_seconds = models.FloatField(
        null=True,
        blank=True,
        help_text="Duración total del vídeo (en segundos), si está disponible.",
    )

    # Velocidad de reproducción (1.0, 1.5, 2.0, etc.)
    playback_rate = models.FloatField(
        default=1.0,
        help_text="Velocidad de reproducción en el momento de la acción.",
    )

    # Calidad seleccionada (ej: 1080p, 720p, auto)
    quality = models.CharField(
        max_length=32,
        blank=True,
        help_text="Calidad de vídeo seleccionada (1080p, 720p, auto, etc.), si se conoce.",
    )

    def __str__(self):
        """
        Representación legible de la interacción con el vídeo.
        """
        return f"Video {self.video_id} - {self.action} at {self.position_seconds}s"


class RecommendationEvent(models.Model):
    """
    Modelo específico para capturar cómo interactúa el usuario con las recomendaciones de contenido.
    Esto es clave para entrenar sistemas de recomendación e IA de rutas de aprendizaje.
    """

    # Relación con el evento genérico (de tipo 'recommendation' normalmente)
    activity_event = models.OneToOneField(
        ActivityEvent,
        on_delete=models.CASCADE,
        related_name="recommendation_event",
        help_text="Evento base relacionado con esta interacción de recomendación.",
    )

    # Identificador del modelo de recomendación utilizado (versión del algoritmo, experimento, etc.)
    model_version = models.CharField(
        max_length=128,
        blank=True,
        help_text="Identificador o versión del modelo de recomendación usado.",
    )

    # Lista de IDs recomendados al usuario (por ejemplo, IDs de cursos)
    # Se almacena como JSON para poder guardar una lista flexible
    recommended_items = models.JSONField(
        blank=True,
        null=True,
        help_text="Lista de elementos recomendados (IDs de cursos, lecciones, etc.) en formato JSON.",
    )

    # ID del ítem que el usuario selecciona finalmente (si selecciona alguno)
    selected_item_id = models.CharField(
        max_length=255,
        blank=True,
        help_text="ID del ítem recomendado sobre el que el usuario ha hecho clic o ha consumido.",
    )

    # Posición (ranking) del ítem seleccionado dentro de la lista de recomendaciones (0,1,2,...)
    selected_item_rank = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Posición en el ranking de recomendaciones del ítem seleccionado por el usuario.",
    )

    # Métrica de score que asignó el modelo al ítem seleccionado (si la tienes)
    selected_item_score = models.FloatField(
        null=True,
        blank=True,
        help_text="Score del modelo para el ítem seleccionado (si se dispone).",
    )

    def __str__(self):
        """
        Representación legible del evento de recomendación.
        """
        return f"Recommendation model={self.model_version} selected={self.selected_item_id}"


class ExperimentAssignment(models.Model):
    """
    Modelo para registrar a qué variante de un experimento (A/B/n testing) se ha asignado cada sesión/usuario.
    Muy útil para analizar qué diseños / cambios funcionan mejor.
    """

    # Nombre del experimento (ej: 'landing_page_hero_test')
    experiment_name = models.CharField(
        max_length=128,
        help_text="Nombre del experimento A/B/n.",
    )

    # Nombre de la variante (ej: 'control', 'variant_a', 'dark_theme')
    variant_name = models.CharField(
        max_length=128,
        help_text="Nombre de la variante asignada (control, variant_a, etc.).",
    )

    # Asignación por sesión (te permite experimentar incluso con usuarios no logados)
    session = models.ForeignKey(
        ActivitySession,
        on_delete=models.CASCADE,
        related_name="experiment_assignments",
        help_text="Sesión a la que se asigna la variante del experimento.",
    )

    # Asignación opcional también por usuario, para análisis más persistente a largo plazo
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="experiment_assignments",
        help_text="Usuario asignado a esta variante (si está autenticado).",
    )

    # Momento en que se realizó la asignación
    assigned_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha y hora en que se realizó la asignación al experimento.",
    )

    def __str__(self):
        """
        Representación legible de la asignación experimental.
        """
        return f"{self.experiment_name} - {self.variant_name} (session {self.session_id})"
