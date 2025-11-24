from django.db import models
from django.conf import settings
from django.utils import timezone
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey


# ---------------------------------------------------------------------------
# ENUMS / CHOICES BÁSICOS
# ---------------------------------------------------------------------------

class AgentType(models.TextChoices):
    """
    Tipo de agente IA según su función principal dentro de HowX.
    """
    GENERIC = "generic", "Agente genérico"
    STUDY_PLANNER = "study_planner", "Planificador de estudio"
    COURSE_RECOMMENDER = "course_recommender", "Recomendador de cursos"
    NOTIFICATION_ORCHESTROR = "notification_orchestrator", "Orquestador de notificaciones"
    CHAT_TUTOR = "chat_tutor", "Tutor conversacional"
    ANALYTICS_ASSISTANT = "analytics_assistant", "Asistente de analítica"


class LearningStyle(models.TextChoices):
    """
    Estilos de aprendizaje típicos. Se usa en el perfil IA de cada usuario.
    """
    UNKNOWN = "unknown", "Desconocido"
    VISUAL = "visual", "Visual"
    AUDITORY = "auditory", "Auditivo"
    READING_WRITING = "reading_writing", "Lectura / escritura"
    KINESTHETIC = "kinesthetic", "Kinestésico"


class DecisionActionType(models.TextChoices):
    """
    Tipo de acción que un agente puede decidir realizar.
    """
    SEND_NOTIFICATION = "send_notification", "Enviar notificación"
    RECOMMEND_CONTENT = "recommend_content", "Recomendar contenido"
    GENERATE_STUDY_PLAN = "generate_study_plan", "Generar plan de estudio"
    ADAPT_DIFFICULTY = "adapt_difficulty", "Ajustar dificultad"
    UPDATE_PROFILE = "update_profile", "Actualizar perfil IA"
    OTHER = "other", "Otro"


class DecisionResultStatus(models.TextChoices):
    """
    Resultado final de una decisión (si se ha ejecutado, fallado, etc.).
    """
    PENDING = "pending", "Pendiente"
    EXECUTED = "executed", "Ejecutada"
    SKIPPED = "skipped", "Saltada"
    FAILED = "failed", "Fallida"


class FeedbackType(models.TextChoices):
    """
    Tipos de feedback que el usuario puede dar sobre las decisiones del agente.
    """
    CLICK = "click", "Click"
    VIEW = "view", "Vista"
    LIKE = "like", "Me gusta"
    DISLIKE = "dislike", "No me gusta"
    EXPLICIT_RATING = "explicit_rating", "Valoración explícita"
    COMMENT = "comment", "Comentario"


class FeedbackSource(models.TextChoices):
    """
    Fuente del feedback: explícito (el usuario lo indica) o implícito (comportamiento).
    """
    EXPLICIT = "explicit", "Explícito"
    IMPLICIT = "implicit", "Implícito"


class LLMRunStatus(models.TextChoices):
    """
    Estado final de una llamada al modelo de lenguaje (LLM).
    """
    SUCCESS = "success", "Éxito"
    ERROR = "error", "Error"
    TIMEOUT = "timeout", "Timeout"
    CANCELLED = "cancelled", "Cancelado"


# ---------------------------------------------------------------------------
# CONFIGURACIÓN DE PROVEEDORES Y MODELOS IA
# ---------------------------------------------------------------------------

class AIModelProvider(models.Model):
    """
    Proveedor de modelos IA (OpenAI, Anthropic, modelo local, etc.)
    """
    # Nombre legible (ej: "OpenAI", "Modelo local GPU oficina")
    name = models.CharField(max_length=100)

    # Slug único que usarás en código / configs (ej: "openai", "local")
    slug = models.SlugField(max_length=100, unique=True)

    # URL base del endpoint (si aplica)
    base_url = models.URLField(blank=True)

    # OJO: en producción es mejor usar variables de entorno,
    # este campo puede quedar vacío o usarse solo en dev.
    api_key = models.CharField(max_length=255, blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Proveedor de modelos IA"
        verbose_name_plural = "Proveedores de modelos IA"

    def __str__(self):
        return self.name


class AIModelConfig(models.Model):
    """
    Configuración de un modelo concreto (gpt-4.1, claude-3, modelo_local_v1…).
    """
    provider = models.ForeignKey(
        AIModelProvider,
        on_delete=models.CASCADE,
        related_name="models",
    )
    # Nombre legible (ej: "GPT-4.1 razonamiento", "Modelo ligero para recomendaciones")
    name = models.CharField(max_length=150)

    # Identificador del modelo en la API del proveedor (ej: "gpt-4.1", "claude-3-sonnet")
    model_id = models.CharField(max_length=200)

    # Límites y parámetros por defecto
    max_input_tokens = models.PositiveIntegerField(default=4096)
    max_output_tokens = models.PositiveIntegerField(default=1024)
    default_temperature = models.FloatField(default=0.2)
    default_top_p = models.FloatField(default=1.0)

    # Si este modelo soporta tools / function calling
    supports_tools = models.BooleanField(default=False)

    # Campo libre para parámetros adicionales
    metadata = models.JSONField(default=dict, blank=True)

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Configuración de modelo IA"
        verbose_name_plural = "Configuraciones de modelos IA"
        unique_together = ("provider", "model_id")

    def __str__(self):
        return f"{self.name} ({self.provider.slug}:{self.model_id})"


# ---------------------------------------------------------------------------
# DEFINICIÓN DE AGENTES Y SUS PROMPTS
# ---------------------------------------------------------------------------

class AgentDefinition(models.Model):
    """
    Definición de un agente IA dentro de HowX.
    Ejemplos:
      - "course_recommender"
      - "daily_study_planner"
      - "notification_orchestrator"
    """
    # Identificador interno estable, tipo slug
    identifier = models.SlugField(max_length=100, unique=True)

    # Nombre legible para el panel de admin
    name = models.CharField(max_length=150)

    # Descripción corta de lo que hace este agente
    description = models.TextField(blank=True)

    # Tipo de agente (planner, recomendador, etc.)
    agent_type = models.CharField(
        max_length=50,
        choices=AgentType.choices,
        default=AgentType.GENERIC,
    )

    # Modelo principal que usa este agente
    primary_model = models.ForeignKey(
        AIModelConfig,
        on_delete=models.PROTECT,
        related_name="agents",
    )

    # Para activar/desactivar el agente sin borrar
    is_active = models.BooleanField(default=True)

    # Config extra específica del agente (umbrales, flags, etc.)
    config = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Definición de agente IA"
        verbose_name_plural = "Definiciones de agentes IA"

    def __str__(self):
        return f"{self.name} ({self.identifier})"


class PromptTemplate(models.Model):
    """
    Plantilla de prompt asociada a un agente y con versionado.
    Te permite probar distintas versiones A/B de prompts.
    """
    agent = models.ForeignKey(
        AgentDefinition,
        on_delete=models.CASCADE,
        related_name="prompt_templates",
    )
    name = models.CharField(max_length=150)
    version = models.CharField(max_length=50, default="v1")
    description = models.TextField(blank=True)

    # Texto del prompt con placeholders (ej: {user_name}, {goals}, etc.)
    template = models.TextField()

    # Esquema del input (opcional) para documentar qué campos espera el prompt
    input_schema = models.JSONField(default=dict, blank=True)

    # Metadatos extra (por ejemplo, tags, flags de experimento, etc.)
    metadata = models.JSONField(default=dict, blank=True)

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Plantilla de prompt"
        verbose_name_plural = "Plantillas de prompt"
        unique_together = ("agent", "name", "version")

    def __str__(self):
        return f"{self.agent.identifier}:{self.name} ({self.version})"


# ---------------------------------------------------------------------------
# PERFIL IA DE USUARIO + SNAPSHOTS DE FEATURES
# ---------------------------------------------------------------------------

class UserAIProfile(models.Model):
    """
    Perfil IA agregado del usuario: nivel general, objetivos, estilo de aprendizaje, etc.
    Este modelo se alimenta a partir de la app activity, courses, payments… y
    sirve como “feature store” de alto nivel para los agentes.
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="ai_profile",
    )

    # Nivel global estimado (puede ser una etiqueta simple: "1º", "medio", "avanzado", etc.)
    global_level = models.CharField(max_length=50, blank=True)

    # Objetivos de estudio a medio/largo plazo
    study_goals = models.TextField(blank=True)

    # Estilo de aprendizaje principal
    learning_style = models.CharField(
        max_length=30,
        choices=LearningStyle.choices,
        default=LearningStyle.UNKNOWN,
    )

    # Dificultad preferida (etiqueta simple)
    preferred_difficulty = models.CharField(
        max_length=50,
        blank=True,
        help_text="Etiqueta simple: 'easy', 'medium', 'hard', etc.",
    )

    # Tags generales sobre el alumno (para segmentaciones)
    tags = models.JSONField(
        default=list,
        blank=True,
        help_text="Lista de etiquetas sobre el alumno (por ejemplo: ['constante', 'se_despista_facil']).",
    )

    # Campo libre para más info agregada del perfil
    metadata = models.JSONField(default=dict, blank=True)

    # Última vez que se recalculó el perfil usando IA
    last_refreshed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Última vez que el perfil fue recalculado por un agente IA.",
    )

    class Meta:
        verbose_name = "Perfil IA de usuario"
        verbose_name_plural = "Perfiles IA de usuario"

    def __str__(self):
        return f"AIProfile({self.user_id})"


class FeatureSnapshot(models.Model):
    """
    Snapshot de features numéricas/categóricas generadas para un usuario
    en un momento concreto. Ideal para auditar por qué el agente tomó ciertas
    decisiones.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="feature_snapshots",
    )
    agent = models.ForeignKey(
        AgentDefinition,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="feature_snapshots",
    )

    # Origen de estas features (de qué proceso vienen)
    source = models.CharField(
        max_length=100,
        help_text="Origen de las features (ej: 'activity_summary', 'manual_update').",
    )

    # Diccionario de features (puede incluir contadores, ratios, flags…)
    features = models.JSONField(
        default=dict,
        help_text="Diccionario de features numéricas/categóricas que se usan como input del agente.",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Snapshot de features"
        verbose_name_plural = "Snapshots de features"
        ordering = ["-created_at"]

    def __str__(self):
        return f"FeatureSnapshot(user={self.user_id}, source={self.source}, at={self.created_at})"


# ---------------------------------------------------------------------------
# SESIONES DE RECOMENDACIÓN E ITEMS RECOMENDADOS
# ---------------------------------------------------------------------------

class RecommendationSession(models.Model):
    """
    Agrupa una “petición de recomendaciones” de un usuario a un agente en un
    contexto concreto (antes de un examen, dentro de un curso, etc.)
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="recommendation_sessions",
    )
    agent = models.ForeignKey(
        AgentDefinition,
        on_delete=models.PROTECT,
        related_name="recommendation_sessions",
    )

    # Contexto genérico con GenericForeignKey (puede ser un curso, una asignatura, un examen, etc.)
    context_content_type = models.ForeignKey(
        ContentType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="recommendation_contexts",
    )
    context_object_id = models.PositiveIntegerField(null=True, blank=True)
    context_object = GenericForeignKey("context_content_type", "context_object_id")

    # Descripción textual del contexto (para debug y analítica)
    context_description = models.TextField(
        blank=True,
        help_text="Descripción textual del contexto (por ejemplo: 'antes de entrar a examen de Resistencia').",
    )

    # Features/signal que entraron a la sesión (puede ser un resumen de FeatureSnapshot)
    input_features = models.JSONField(default=dict, blank=True)

    requested_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    # Estado simple de la sesión
    status = models.CharField(
        max_length=20,
        default="completed",
        help_text="Estado simple de la sesión (ej: 'completed', 'error').",
    )
    error_message = models.TextField(blank=True)

    class Meta:
        verbose_name = "Sesión de recomendaciones"
        verbose_name_plural = "Sesiones de recomendaciones"
        ordering = ["-requested_at"]

    def __str__(self):
        return f"RecSession({self.id}) for user {self.user_id}"


class RecommendationItem(models.Model):
    """
    Cada recomendación concreta generada dentro de una RecommendationSession.
    El target es genérico: puede ser Course, Lesson, Product, etc.
    """
    session = models.ForeignKey(
        RecommendationSession,
        on_delete=models.CASCADE,
        related_name="items",
    )

    target_content_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
        related_name="recommended_items",
    )
    target_object_id = models.PositiveIntegerField()
    target_object = GenericForeignKey("target_content_type", "target_object_id")

    # Ranking de la recomendación dentro de la sesión
    rank = models.PositiveIntegerField(
        help_text="Posición de la recomendación en el ranking (1 = la más recomendada).",
    )

    # Score devuelto por el modelo (si aplica)
    score = models.FloatField(
        null=True,
        blank=True,
        help_text="Score de la recomendación devuelto por el modelo (si existe).",
    )

    # Explicación que podrías mostrar al usuario (por qué le recomendamos esto)
    reason_text = models.TextField(
        blank=True,
        help_text="Explicación textual que se puede mostrar al alumno sobre por qué se le recomienda esto.",
    )

    # Metadatos (probabilidades, features clave, flags…)
    metadata = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Item recomendado"
        verbose_name_plural = "Items recomendados"
        ordering = ["session", "rank"]
        unique_together = ("session", "target_content_type", "target_object_id")

    def __str__(self):
        return f"RecommendationItem(session={self.session_id}, rank={self.rank})"


# ---------------------------------------------------------------------------
# PLANES DE ESTUDIO GENERADOS POR IA
# ---------------------------------------------------------------------------

class StudyPlan(models.Model):
    """
    Plan de estudio personalizado generado por un agente para un usuario.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="study_plans",
    )
    agent = models.ForeignKey(
        AgentDefinition,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="study_plans",
        help_text="Agente responsable de generar o actualizar este plan.",
    )

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    # Objetivo principal del plan
    goal = models.TextField(
        blank=True,
        help_text="Objetivo principal del plan (ej: aprobar X asignatura en la convocatoria de enero).",
    )

    # Horizonte temporal aproximado
    time_horizon_days = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Horizonte temporal objetivo del plan (por ejemplo 30 días).",
    )

    is_active = models.BooleanField(default=True)

    # De qué sesión de recomendaciones salió este plan (si aplica)
    generated_from_session = models.ForeignKey(
        RecommendationSession,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="generated_study_plans",
    )

    metadata = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Plan de estudio"
        verbose_name_plural = "Planes de estudio"

    def __str__(self):
        return f"StudyPlan({self.id}) for user {self.user_id}"


class StudyPlanStepStatus(models.TextChoices):
    """
    Estado de cada paso dentro de un plan de estudio.
    """
    PENDING = "pending", "Pendiente"
    IN_PROGRESS = "in_progress", "En progreso"
    DONE = "done", "Completado"
    SKIPPED = "skipped", "Saltado"


class StudyPlanStep(models.Model):
    """
    Paso individual de un plan de estudio (por ejemplo:
    “ver vídeo X”, “hacer test Y”, “repasar apuntes Z”).
    """
    plan = models.ForeignKey(
        StudyPlan,
        on_delete=models.CASCADE,
        related_name="steps",
    )

    # Orden del paso dentro del plan
    order_index = models.PositiveIntegerField(
        help_text="Orden dentro del plan (1, 2, 3, ...).",
    )

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    # Target genérico (clase, bloque, curso, examen…)
    target_content_type = models.ForeignKey(
        ContentType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="study_plan_steps",
        help_text="Contenido concreto al que hace referencia el paso (clase, bloque, curso...).",
    )
    target_object_id = models.PositiveIntegerField(null=True, blank=True)
    target_object = GenericForeignKey("target_content_type", "target_object_id")

    estimated_minutes = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Tiempo estimado para completar este paso.",
    )

    due_date = models.DateField(
        null=True,
        blank=True,
        help_text="Fecha objetivo para completar este paso.",
    )

    status = models.CharField(
        max_length=20,
        choices=StudyPlanStepStatus.choices,
        default=StudyPlanStepStatus.PENDING,
    )

    # Información explicable de IA
    ai_confidence = models.FloatField(
        null=True,
        blank=True,
        help_text="Confianza del agente en que este paso es adecuado (0-1).",
    )
    ai_reasoning = models.TextField(
        blank=True,
        help_text="Resumen del razonamiento del agente sobre por qué este paso está en el plan.",
    )

    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        verbose_name = "Paso de plan de estudio"
        verbose_name_plural = "Pasos de plan de estudio"
        ordering = ["plan", "order_index"]
        unique_together = ("plan", "order_index")

    def __str__(self):
        return f"Step {self.order_index} of StudyPlan({self.plan_id})"


# ---------------------------------------------------------------------------
# DECISIONES DEL AGENTE + FEEDBACK
# ---------------------------------------------------------------------------

class AgentDecision(models.Model):
    """
    Registro de cada decisión tomada por un agente IA
    que pueda impactar en la experiencia del usuario:
      - Enviar una notificación
      - Recomendar un curso
      - Cambiar dificultad
      - Actualizar su perfil IA
    """
    agent = models.ForeignKey(
        AgentDefinition,
        on_delete=models.PROTECT,
        related_name="decisions",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="agent_decisions",
    )

    action_type = models.CharField(
        max_length=50,
        choices=DecisionActionType.choices,
        default=DecisionActionType.OTHER,
    )

    # Objeto principal sobre el que se aplica la decisión (genérico)
    target_content_type = models.ForeignKey(
        ContentType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="agent_decision_targets",
        help_text="Objeto principal sobre el que actúa la decisión (curso, notif. concreta, etc.).",
    )
    target_object_id = models.PositiveIntegerField(null=True, blank=True)
    target_object = GenericForeignKey("target_content_type", "target_object_id")

    # Contexto usado para tomar la decisión (features, hora del día, etc.)
    context = models.JSONField(
        default=dict,
        blank=True,
        help_text="Contexto que el agente usó para decidir (ej: últimas actividades, hora del día...).",
    )

    # Parámetros concretos para ejecutar la acción (payload de la notif, parámetros del plan, etc.)
    parameters = models.JSONField(
        default=dict,
        blank=True,
        help_text="Parámetros concretos de la decisión (ej: payload de una notificación).",
    )

    # Score o ranking interno
    score = models.FloatField(
        null=True,
        blank=True,
        help_text="Score interno que usó el agente para priorizar esta acción.",
    )

    # Confianza estimada de la decisión
    confidence = models.FloatField(
        null=True,
        blank=True,
        help_text="Confianza del agente en esta decisión (0-1).",
    )

    # Timestamps de decisión y ejecución
    decided_at = models.DateTimeField(
        default=timezone.now,
        help_text="Momento en el que se tomó la decisión.",
    )
    executed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Momento en el que se ejecutó realmente la decisión (si aplica).",
    )

    # Resultado final de la decisión
    result_status = models.CharField(
        max_length=20,
        choices=DecisionResultStatus.choices,
        default=DecisionResultStatus.PENDING,
    )
    error_message = models.TextField(blank=True)

    class Meta:
        verbose_name = "Decisión de agente"
        verbose_name_plural = "Decisiones de agentes"
        ordering = ["-decided_at"]

    def __str__(self):
        return f"AgentDecision({self.id}) {self.agent.identifier} -> {self.action_type}"


class AgentFeedback(models.Model):
    """
    Feedback (explícito o implícito) que el usuario genera sobre una decisión.
    Esto es clave para cerrar el loop de aprendizaje (qué funciona, qué no).
    """
    decision = models.ForeignKey(
        AgentDecision,
        on_delete=models.CASCADE,
        related_name="feedbacks",
        help_text="Decisión a la que se asocia este feedback.",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="agent_feedbacks",
    )

    feedback_type = models.CharField(
        max_length=30,
        choices=FeedbackType.choices,
    )

    # Para valoraciones explícitas (1-5 estrellas, por ejemplo)
    rating = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        help_text="Valoración explícita, por ejemplo de 1 a 5.",
    )

    comment = models.TextField(blank=True)

    source = models.CharField(
        max_length=20,
        choices=FeedbackSource.choices,
        default=FeedbackSource.IMPLICIT,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Feedback a decisión de agente"
        verbose_name_plural = "Feedbacks a decisiones de agentes"

    def __str__(self):
        return f"Feedback({self.feedback_type}) by user {self.user_id} on decision {self.decision_id}"


# ---------------------------------------------------------------------------
# LOGS DE LLAMADAS A LLM (TRAZABILIDAD / COSTE / DEBUG)
# ---------------------------------------------------------------------------

class LLMCallLog(models.Model):
    """
    Log detallado de cada llamada al modelo de lenguaje.
    Útil para:
      - Auditar prompts
      - Medir latencias y costes
      - Ver qué agente/modelo está fallando
    """
    agent = models.ForeignKey(
        AgentDefinition,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="llm_calls",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="llm_calls",
        help_text="Usuario final asociado a la llamada, si existe.",
    )
    model_config = models.ForeignKey(
        AIModelConfig,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="llm_calls",
    )
    prompt_template = models.ForeignKey(
        PromptTemplate,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="llm_calls",
    )

    # ID de correlación con tu backend (request, task, etc.)
    request_id = models.CharField(
        max_length=100,
        blank=True,
        help_text="ID interno para correlacionar esta llamada con una request HTTP o tarea asíncrona.",
    )

    # Métricas de tokens y latencia
    input_tokens = models.PositiveIntegerField(null=True, blank=True)
    output_tokens = models.PositiveIntegerField(null=True, blank=True)
    total_tokens = models.PositiveIntegerField(null=True, blank=True)
    latency_ms = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Tiempo de respuesta del proveedor en milisegundos.",
    )

    # Parámetros de sampling usados
    temperature = models.FloatField(null=True, blank=True)
    top_p = models.FloatField(null=True, blank=True)

    stop_sequences = models.JSONField(
        default=list,
        blank=True,
        help_text="Lista de secuencias de parada usadas en la llamada.",
    )

    tool_calls = models.JSONField(
        default=list,
        blank=True,
        help_text="Resumen de tool calls/herramientas usadas por el modelo (si aplica).",
    )

    # Para debugging: solo un extracto (no guardar contenido sensible completo)
    raw_prompt_excerpt = models.TextField(
        blank=True,
        help_text="Solo un extracto del prompt para debugging (no guardar prompts completos sensibles).",
    )
    raw_response_excerpt = models.TextField(
        blank=True,
        help_text="Solo un extracto de la respuesta para debugging.",
    )

    status = models.CharField(
        max_length=20,
        choices=LLMRunStatus.choices,
        default=LLMRunStatus.SUCCESS,
    )
    error_message = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Log de llamada LLM"
        verbose_name_plural = "Logs de llamadas LLM"
        ordering = ["-created_at"]

    def __str__(self):
        return f"LLMCallLog({self.id}) status={self.status}"
