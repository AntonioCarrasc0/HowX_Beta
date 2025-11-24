from django.conf import settings
from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator

# ============================================================
# Constantes de elección para varios modelos
# ============================================================

class ShipmentStatus(models.TextChoices):
    """
    Posibles estados de un envío.
    """
    PENDING = "pending", "Pendiente"                     # Creado pero no procesado
    PROCESSING = "processing", "Procesando"              # Preparando paquete/etiqueta
    READY_FOR_PICKUP = "ready_for_pickup", "Listo para recogida"
    IN_TRANSIT = "in_transit", "En tránsito"             # El transportista lo tiene
    OUT_FOR_DELIVERY = "out_for_delivery", "En reparto"
    DELIVERED = "delivered", "Entregado"
    RETURN_REQUESTED = "return_requested", "Devolución solicitada"
    RETURNED = "returned", "Devuelto"
    FAILED = "failed", "Fallido"                         # Incidencia grave
    CANCELLED = "cancelled", "Cancelado"                 # Envío cancelado

class IssueType(models.TextChoices):
    """
    Tipos de incidencias que se pueden registrar para un envío.
    """
    DELAY = "delay", "Retraso"
    ADDRESS_PROBLEM = "address_problem", "Problema de dirección"
    DAMAGED = "damaged", "Producto dañado"
    LOST = "lost", "Paquete perdido"
    OTHER = "other", "Otro"

# ============================================================
# Dirección de envío
# ============================================================

class ShippingAddress(models.Model):
    """
    Dirección de envío que un usuario puede reutilizar en diferentes pedidos.
    Se separa del modelo de usuario para poder tener múltiples direcciones.
    """

    # Relación opcional con el usuario dueño de la dirección
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="shipping_addresses",
        null=True,
        blank=True,
        help_text="Usuario al que pertenece esta dirección (si aplica).",
    )

    # Nombre que identifique a esta dirección (ej: 'Casa', 'Oficina')
    label = models.CharField(
        max_length=100,
        blank=True,
        help_text="Etiqueta interna para identificar la dirección (ej.: 'Casa', 'Oficina').",
    )

    # Nombre completo de la persona que recibirá el paquete
    full_name = models.CharField(
        max_length=255,
        help_text="Nombre completo del destinatario.",
    )

    # Número de teléfono para el repartidor
    phone_number = models.CharField(
        max_length=50,
        help_text="Teléfono de contacto para la entrega.",
    )

    # Campos típicos de dirección
    line1 = models.CharField(
        max_length=255,
        help_text="Línea 1 de la dirección (calle y número).",
    )
    line2 = models.CharField(
        max_length=255,
        blank=True,
        help_text="Línea 2 de la dirección (piso, puerta, escalera, etc.).",
    )
    city = models.CharField(
        max_length=100,
        help_text="Ciudad o localidad.",
    )
    state = models.CharField(
        max_length=100,
        blank=True,
        help_text="Provincia/estado, si aplica.",
    )
    postal_code = models.CharField(
        max_length=20,
        help_text="Código postal.",
    )
    country_code = models.CharField(
        max_length=2,
        help_text="Código de país en formato ISO 3166-1 alpha-2 (ej.: 'ES').",
    )

    # Indicador de si esta dirección es la principal del usuario
    is_default = models.BooleanField(
        default=False,
        help_text="Indica si esta es la dirección principal por defecto del usuario.",
    )

    # Campos de auditoría
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha y hora en la que se creó la dirección.",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Fecha y hora de la última actualización de la dirección.",
    )

    class Meta:
        verbose_name = "Dirección de envío"
        verbose_name_plural = "Direcciones de envío"
        ordering = ["-created_at"]

    def __str__(self):
        """
        Representación legible de la dirección.
        """
        return f"{self.full_name} - {self.line1}, {self.city} ({self.country_code})"


# ============================================================
# Zonas de envío (útil para definir reglas de precio y entrega)
# ============================================================

class ShippingZone(models.Model):
    """
    Define zonas de envío lógicas (por país, región, CP, etc.).
    Permite aplicar distintas reglas de precios, tiempos de entrega o transportistas.
    """

    name = models.CharField(
        max_length=100,
        help_text="Nombre de la zona de envío (ej.: 'España peninsular', 'UE', 'Latinoamérica').",
    )
    country_codes = models.JSONField(
        default=list,
        help_text="Lista de códigos de países (ISO 3166-1 alpha-2) incluidos en la zona.",
    )
    postal_code_patterns = models.JSONField(
        default=list,
        blank=True,
        help_text="Lista de patrones de Códigos Postales (ej.: ['28*', '29*']) para filtrar dentro del país.",
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Indica si la zona está activa para nuevas compras.",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de creación de la zona de envío.",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Última modificación de la zona de envío.",
    )

    class Meta:
        verbose_name = "Zona de envío"
        verbose_name_plural = "Zonas de envío"

    def __str__(self):
        """
        Devuelve el nombre de la zona.
        """
        return self.name


# ============================================================
# Transportista (carrier)
# ============================================================

class Carrier(models.Model):
    """
    Representa un transportista externo (Correos, SEUR, DHL, etc.).
    Permite asociar envíos a un proveedor logístico concreto y guardar configuración.
    """

    name = models.CharField(
        max_length=100,
        help_text="Nombre comercial del transportista (ej.: 'Correos', 'DHL Express').",
    )
    code = models.CharField(
        max_length=50,
        unique=True,
        help_text="Código interno para identificar al transportista (ej.: 'CORREOS', 'DHL').",
    )

    # Plantilla de URL para tracking (ej.: 'https://dhl.com/track?code={tracking_number}')
    tracking_url_template = models.CharField(
        max_length=500,
        blank=True,
        help_text="Plantilla de la URL para tracking, usando {tracking_number} como placeholder.",
    )

    # Tiempo medio de entrega estimado (en días) para este transportista
    average_delivery_days = models.PositiveIntegerField(
        default=3,
        help_text="Tiempo medio estimado de entrega (en días).",
    )

    supports_cod = models.BooleanField(
        default=False,
        help_text="Indica si el transportista admite pago contra reembolso.",
    )

    is_active = models.BooleanField(
        default=True,
        help_text="Si está desactivado, no se ofrecerá en nuevas compras.",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de creación del transportista.",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Fecha de última actualización del transportista.",
    )

    class Meta:
        verbose_name = "Transportista"
        verbose_name_plural = "Transportistas"
        ordering = ["name"]

    def __str__(self):
        """
        Representación legible del transportista.
        """
        return self.name

    def get_tracking_url(self, tracking_number: str) -> str:
        """
        Devuelve la URL de tracking reemplazando el placeholder {tracking_number}.
        Si no hay plantilla configurada, devuelve cadena vacía.
        """
        if not self.tracking_url_template:
            return ""
        return self.tracking_url_template.format(tracking_number=tracking_number)


# ============================================================
# Métodos de envío (reglas de precio y estimación)
# ============================================================

class ShippingMethod(models.Model):
    """
    Método de envío que se ofrece al usuario en el checkout.
    Se puede asociar a un transportista y a una zona de envío.
    """

    name = models.CharField(
        max_length=150,
        help_text="Nombre visible para el usuario (ej.: 'Envío estándar 48-72h').",
    )
    code = models.CharField(
        max_length=50,
        unique=True,
        help_text="Código interno del método de envío (ej.: 'STANDARD_48', 'EXPRESS_24').",
    )

    description = models.TextField(
        blank=True,
        help_text="Descripción que verá el usuario al seleccionar el método.",
    )

    # Relación con la zona de envío
    zone = models.ForeignKey(
        ShippingZone,
        on_delete=models.CASCADE,
        related_name="shipping_methods",
        help_text="Zona de envío a la que se aplica este método.",
    )

    # Relación con el transportista
    carrier = models.ForeignKey(
        Carrier,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="shipping_methods",
        help_text="Transportista principal que gestionará este método.",
    )

    # Precio base del envío
    base_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Coste fijo base del envío.",
    )

    # Precio adicional por kilo (si lo quieres usar para ajustar precios)
    price_per_kg = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Coste adicional por kg (si aplica).",
    )

    # Peso mínimo y máximo (para aplicar este método según peso del pedido)
    min_weight_kg = models.DecimalField(
        max_digits=8,
        decimal_places=3,
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Peso mínimo del pedido para poder usar este método.",
    )
    max_weight_kg = models.DecimalField(
        max_digits=8,
        decimal_places=3,
        null=True,
        blank=True,
        help_text="Peso máximo del pedido para poder usar este método (null = sin límite).",
    )

    # Estimación de entrega
    min_delivery_days = models.PositiveIntegerField(
        default=2,
        help_text="Número mínimo estimado de días para entrega.",
    )
    max_delivery_days = models.PositiveIntegerField(
        default=5,
        help_text="Número máximo estimado de días para entrega.",
    )

    is_active = models.BooleanField(
        default=True,
        help_text="Indica si el método está disponible para nuevos pedidos.",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de creación del método de envío.",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Última modificación del método de envío.",
    )

    class Meta:
        verbose_name = "Método de envío"
        verbose_name_plural = "Métodos de envío"

    def __str__(self):
        """
        Devuelve el nombre del método como representación legible.
        """
        return self.name


# ============================================================
# Envío principal (Shipment)
# ============================================================

class Shipment(models.Model):
    """
    Representa un envío asociado a un pedido (order).
    Puede contener uno o varios ShipmentItem, y se relaciona con un método de envío,
    un transportista y una dirección de envío concreta (copiada del momento del pedido).
    """

    # Relación con el pedido de la app de pagos (ajusta 'payments.Order' al nombre real)
    order = models.ForeignKey(
        "payments.Order",
        on_delete=models.CASCADE,
        related_name="shipments",
        help_text="Pedido al que pertenece este envío.",
    )

    # Usuario (redundante a veces, pero útil para consultas rápidas)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="shipments",
        help_text="Usuario al que va dirigido este envío.",
    )

    # Dirección de envío (se suele copiar en campos planos para conservar snapshot)
    shipping_address = models.ForeignKey(
        ShippingAddress,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="shipments",
        help_text="Dirección de envío asociada al momento de la compra.",
    )

    # Snapshot de la dirección en texto plano para no depender de cambios posteriores
    address_snapshot = models.JSONField(
        default=dict,
        help_text="Copia de la dirección completa en el momento de crear el envío.",
    )

    # Método de envío y transportista
    shipping_method = models.ForeignKey(
        ShippingMethod,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="shipments",
        help_text="Método de envío seleccionado.",
    )
    carrier = models.ForeignKey(
        Carrier,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="shipments",
        help_text="Transportista que gestionará el envío.",
    )

    # Datos de tracking
    tracking_number = models.CharField(
        max_length=100,
        blank=True,
        help_text="Número de seguimiento facilitado por el transportista.",
    )

    status = models.CharField(
        max_length=50,
        choices=ShipmentStatus.choices,
        default=ShipmentStatus.PENDING,
        db_index=True,
        help_text="Estado actual del envío.",
    )

    # Peso total del paquete
    total_weight_kg = models.DecimalField(
        max_digits=8,
        decimal_places=3,
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Peso total estimado del paquete (en kg).",
    )

    # Tiempos de proceso y entrega
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de creación del envío.",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Fecha de última actualización del envío.",
    )
    shipped_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Fecha en la que el transportista recogió el paquete.",
    )
    delivered_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Fecha en la que el paquete fue entregado al cliente.",
    )
    estimated_delivery_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Fecha estimada de entrega calculada.",
    )

    # URL de la etiqueta de envío (PDF, imagen) si la generas con un proveedor
    label_url = models.URLField(
        max_length=500,
        blank=True,
        help_text="URL donde se almacena la etiqueta de envío.",
    )

    # Información extra para depurar y usar en IA
    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Campo genérico para guardar datos adicionales (payloads, flags, etc.).",
    )

    notes = models.TextField(
        blank=True,
        help_text="Notas internas sobre el envío (incidencias, comentarios del staff, etc.).",
    )

    class Meta:
        verbose_name = "Envío"
        verbose_name_plural = "Envíos"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["created_at"]),
            models.Index(fields=["tracking_number"]),
        ]

    def __str__(self):
        """
        Representación legible de un envío, útil en el admin.
        """
        return f"Shipment #{self.id} - Order #{self.order_id} - {self.get_status_display()}"

    def mark_as_shipped(self):
        """
        Marca el envío como enviado y guarda la fecha/hora actual.
        """
        self.status = ShipmentStatus.IN_TRANSIT
        self.shipped_at = timezone.now()
        self.save(update_fields=["status", "shipped_at", "updated_at"])

    def mark_as_delivered(self):
        """
        Marca el envío como entregado y guarda la fecha/hora actual.
        """
        self.status = ShipmentStatus.DELIVERED
        self.delivered_at = timezone.now()
        self.save(update_fields=["status", "delivered_at", "updated_at"])

    def get_tracking_url(self) -> str:
        """
        Devuelve la URL de tracking a partir del carrier y el tracking_number.
        """
        if not self.carrier or not self.tracking_number:
            return ""
        return self.carrier.get_tracking_url(self.tracking_number)


# ============================================================
# Detalle de ítems dentro de un envío
# ============================================================

class ShipmentItem(models.Model):
    """
    Representa cada línea de producto incluida en un envío.
    Se vincula con el Shipment y con la línea de pedido (OrderItem) original.
    """

    shipment = models.ForeignKey(
        Shipment,
        on_delete=models.CASCADE,
        related_name="items",
        help_text="Envío al que pertenece este ítem.",
    )

    # Referencia a la línea del pedido original (ajusta 'payments.OrderItem' al nombre real)
    order_item = models.ForeignKey(
        "payments.OrderItem",
        on_delete=models.PROTECT,
        related_name="shipment_items",
        help_text="Línea de pedido asociada a este ítem de envío.",
    )

    quantity = models.PositiveIntegerField(
        default=1,
        help_text="Cantidad enviada de esta línea.",
    )

    # Peso estimado de la unidad (para análisis de costes/logística)
    unit_weight_kg = models.DecimalField(
        max_digits=8,
        decimal_places=3,
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Peso de una unidad de producto (en kg).",
    )

    # Snapshot mínimo de información de producto (por si se borra o cambia)
    product_snapshot = models.JSONField(
        default=dict,
        help_text="Copia minimal de información del producto en el momento del envío.",
    )

    class Meta:
        verbose_name = "Ítem de envío"
        verbose_name_plural = "Ítems de envío"

    def __str__(self):
        """
        Representación legible del ítem de envío.
        """
        return f"ShipmentItem #{self.id} - Shipment #{self.shipment_id}"


# ============================================================
# Historial de estados (tracking interno)
# ============================================================

class ShipmentStatusHistory(models.Model):
    """
    Guarda el histórico de cambios de estado de un Shipment.
    Útil para análisis de tiempos (para IA) y para auditoría.
    """

    shipment = models.ForeignKey(
        Shipment,
        on_delete=models.CASCADE,
        related_name="status_history",
        help_text="Envío al que corresponde este cambio de estado.",
    )

    previous_status = models.CharField(
        max_length=50,
        choices=ShipmentStatus.choices,
        null=True,
        blank=True,
        help_text="Estado anterior del envío (si existía).",
    )
    new_status = models.CharField(
        max_length=50,
        choices=ShipmentStatus.choices,
        help_text="Nuevo estado del envío.",
    )

    changed_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha y hora en la que se produjo el cambio.",
    )

    # Datos adicionales, como payload de webhooks del transportista
    raw_payload = models.JSONField(
        default=dict,
        blank=True,
        help_text="Datos crudos recibidos (por ejemplo, de un webhook del transportista).",
    )

    note = models.TextField(
        blank=True,
        help_text="Comentario interno sobre este cambio de estado.",
    )

    class Meta:
        verbose_name = "Historial de estado de envío"
        verbose_name_plural = "Historial de estados de envío"
        ordering = ["-changed_at"]

    def __str__(self):
        """
        Representación legible del registro de historial.
        """
        return f"Shipment #{self.shipment_id}: {self.previous_status} -> {self.new_status}"


# ============================================================
# Time slots de entrega (para optimización de recomendaciones)
# ============================================================

class DeliveryTimeSlot(models.Model):
    """
    Ventanas horarias de entrega preferidas por el usuario.
    Puedes recomendar slots óptimos en función de su disponibilidad y tu logística.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="delivery_time_slots",
        help_text="Usuario que define esta ventana horaria.",
    )

    weekday = models.PositiveSmallIntegerField(
        help_text="Día de la semana (0 = lunes, 6 = domingo).",
    )

    start_time = models.TimeField(
        help_text="Hora de inicio de la ventana de entrega deseada.",
    )
    end_time = models.TimeField(
        help_text="Hora de fin de la ventana de entrega deseada.",
    )

    is_active = models.BooleanField(
        default=True,
        help_text="Permite activar/desactivar esta preferencia sin borrarla.",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de creación de la ventana horaria.",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Última modificación de la ventana horaria.",
    )

    class Meta:
        verbose_name = "Ventana horaria de entrega"
        verbose_name_plural = "Ventanas horarias de entrega"
        unique_together = ("user", "weekday", "start_time", "end_time")

    def __str__(self):
        """
        Representación legible del slot.
        """
        return f"{self.user} - weekday {self.weekday} ({self.start_time}-{self.end_time})"


# ============================================================
# Incidencias en el envío
# ============================================================

class ShipmentIssue(models.Model):
    """
    Incidencias reportadas sobre un envío (retraso, daño, dirección incorrecta, etc.).
    Pueden ser reportadas por el usuario o detectadas internamente.
    """

    shipment = models.ForeignKey(
        Shipment,
        on_delete=models.CASCADE,
        related_name="issues",
        help_text="Envío al que se refiere la incidencia.",
    )

    reported_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reported_shipment_issues",
        help_text="Usuario que reporta la incidencia (si aplica).",
    )

    issue_type = models.CharField(
        max_length=50,
        choices=IssueType.choices,
        default=IssueType.OTHER,
        help_text="Tipo principal de incidencia.",
    )

    description = models.TextField(
        help_text="Descripción detallada de la incidencia.",
    )

    # Estado básico de resolución (podrías hacer choices más detallados si quieres)
    is_resolved = models.BooleanField(
        default=False,
        help_text="Indica si la incidencia ha sido resuelta.",
    )
    resolved_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Fecha en que se marcó como resuelta.",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de creación de la incidencia.",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Última actualización de la incidencia.",
    )

    class Meta:
        verbose_name = "Incidencia de envío"
        verbose_name_plural = "Incidencias de envío"
        ordering = ["-created_at"]

    def __str__(self):
        """
        Representación legible de la incidencia.
        """
        return f"Issue {self.issue_type} - Shipment #{self.shipment_id}"

    def mark_resolved(self):
        """
        Marca la incidencia como resuelta y guarda fecha/hora.
        """
        self.is_resolved = True
        self.resolved_at = timezone.now()
        self.save(update_fields=["is_resolved", "resolved_at", "updated_at"])
