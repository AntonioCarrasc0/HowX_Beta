from django.db import models  # Import básico para definir modelos de Django
from django.conf import settings  # Para referenciar al modelo de usuario configurado (AUTH_USER_MODEL)
from django.utils import timezone  # Para trabajar con fechas y horas
from django.core.validators import MinValueValidator, MaxValueValidator  # Validadores numéricos
from django.utils.translation import gettext_lazy as _  # Opcional: para textos traducibles en choices
from products.models import Product  # Referencia a los productos que se pueden comprar
from decimal import Decimal


# -------------------------------------------------------------------
# CHOICES / ENUMS
# -------------------------------------------------------------------

class CurrencyChoices(models.TextChoices):
    """Define las monedas soportadas para los pagos."""
    EUR = "EUR", _("Euro")       # Pagos en euros
    USD = "USD", _("US Dollar")  # Pagos en dólares (por si en el futuro vendes fuera de España)


class PaymentStatus(models.TextChoices):
    """Estados posibles de un pago completo (ej: pedido)."""
    PENDING = "PENDING", _("Pendiente")      # Pedido creado pero el pago aún no se ha completado
    PARTIALLY_PAID = "PARTIALLY_PAID", _("Parcialmente pagado")  # Ha recibido al menos un pago, pero no el total
    COMPLETED = "COMPLETED", _("Completado") # Pago confirmado correctamente
    FAILED = "FAILED", _("Fallido")          # Hubo un error en el pago
    REFUNDED = "REFUNDED", _("Reembolsado")  # El pago se devolvió total o parcialmente


class DiscountType(models.TextChoices):
    """Tipo de descuento aplicado."""
    PERCENTAGE = "PERCENTAGE", _("Porcentaje")      # Ej: 10% de descuento
    FIXED_AMOUNT = "FIXED_AMOUNT", _("Importe fijo")  # Ej: 10€ de descuento


class DiscountScope(models.TextChoices):
    """
    Ámbito de aplicación del descuento.
    Esto permite reutilizar un mismo modelo Discount para múltiples escenarios.
    """
    ORDER = "ORDER", _("Pedido completo")              # El descuento se aplica al total del pedido
    PRODUCT = "PRODUCT", _("Producto específico")      # Aplica sólo a ciertos productos
    VOLUME = "VOLUME", _("Descuento por volumen")      # Aplica si se compra cierta cantidad
    REFERRAL = "REFERRAL", _("Por recomendación")      # Aplica si viene por recomendación / referido
    AFFILIATE = "AFFILIATE", _("Afiliado")            # Descuento ligado a un código de afiliado


# -------------------------------------------------------------------
# MODELO DE DESCUENTOS / CUPONES
# -------------------------------------------------------------------

class Discount(models.Model):
    """
    Representa cualquier tipo de descuento:
    - cupón con código (BLACKFRIDAY, HOWX10, etc.)
    - descuento por volumen (ej: compra 3 o más y obtén un 15%)
    - descuento por recomendación o afiliado
    """
    name = models.CharField(
        max_length=255,
        help_text="Nombre interno del descuento, para identificarlo en el panel de administración.",
    )
    # Código que el usuario introduce (opcional si es volumen automático)
    code = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        unique=True,
        help_text="Código que el usuario debe introducir (por ejemplo: HOWX10). Vacío si es un descuento automático.",
    )
    # Tipo: porcentaje o importe fijo
    discount_type = models.CharField(
        max_length=20,
        choices=DiscountType.choices,
        help_text="Indica si el descuento es un porcentaje o un importe fijo.",
    )
    # Valor numérico del descuento
    value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Valor del descuento (ej: 10.00 para 10€ o 10.00 para 10% según el tipo).",
        validators=[MinValueValidator(0)],
    )
    # Ámbito del descuento (pedido completo, producto, volumen, etc.)
    scope = models.CharField(
        max_length=20,
        choices=DiscountScope.choices,
        help_text="Define a qué aplica el descuento (pedido, producto, volumen, referido, afiliado...).",
    )
    # Relación opcional con productos concretos (si scope = PRODUCT)
    products = models.ManyToManyField(
        Product,
        blank=True,
        related_name="discounts",
        help_text="Productos a los que aplica este descuento, si corresponde.",
    )
    # Mínimo de unidades totales del pedido para que aplique (para volumen)
    min_total_quantity = models.PositiveIntegerField(
        blank=True,
        null=True,
        help_text="Cantidad mínima total de unidades en el pedido para aplicar este descuento (para descuentos por volumen).",
    )
    # Importe mínimo del pedido para que se pueda usar
    min_order_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Importe mínimo del pedido para que el descuento sea válido.",
        validators=[MinValueValidator(0)],
    )
    # Fechas de validez
    active_from = models.DateTimeField(
        blank=True,
        null=True,
        help_text="Fecha desde la que el descuento está activo.",
    )
    active_until = models.DateTimeField(
        blank=True,
        null=True,
        help_text="Fecha hasta la que el descuento está activo.",
    )
    # Número máximo de usos global
    max_uses = models.PositiveIntegerField(
        blank=True,
        null=True,
        help_text="Límite global de usos de este descuento. Deja vacío para ilimitado.",
    )
    current_uses = models.PositiveIntegerField(
        default=0,
        help_text="Número de veces que el descuento ha sido utilizado.",
    )
    # ¿Se aplica automáticamente cuando se cumplen las condiciones? (ej: volumen)
    auto_apply = models.BooleanField(
        default=False,
        help_text="Si está activo, se aplicará automáticamente si el pedido cumple las condiciones.",
    )
    # Descuento ligado a un usuario que recomienda (para referrals)
    referrer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="referral_discounts",
        help_text="Usuario que genera este descuento para referidos, si aplica.",
    )
    # Descuento ligado a un afiliado concreto
    affiliate_code = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Código de afiliado asociado a este descuento, si procede.",
    )
    # Campo genérico para marcar si está activo
    is_active = models.BooleanField(
        default=True,
        help_text="Indica si el descuento está actualmente activo.",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de creación del descuento.",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="discounts_created",
        help_text="Usuario que creó este descuento.",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Fecha de última actualización del descuento.",
    )

    class Meta:
        verbose_name = "Discount"
        verbose_name_plural = "Discounts"

    def __str__(self):
        """Representación legible del descuento."""
        # Muestra el nombre y el código si existe
        if self.code:
            return f"{self.name} ({self.code})"
        return self.name

    def is_valid_now(self):
        """
        Comprueba si el descuento está activo en este momento según fechas y flag is_active.
        Esta función la puedes usar al intentar aplicar el descuento a un pedido.
        """
        # Si no está activo, devolvemos False
        if not self.is_active:
            return False

        now = timezone.now()  # Obtenemos el momento actual
        # Comprobamos si está dentro del rango de fechas (si están definidas)
        if self.active_from and now < self.active_from:
            return False
        if self.active_until and now > self.active_until:
            return False

        # Comprobamos límite de usos, si existe
        if self.max_uses is not None and self.current_uses >= self.max_uses:
            return False

        # Si pasa todas las condiciones, es válido
        return True

    def increment_usage(self):
        """
        Incrementa en 1 el número de usos del descuento.
        Llamar a esto cuando se confirme un pedido que lo use.
        """
        self.current_uses += 1
        self.save(update_fields=["current_uses"])


# -------------------------------------------------------------------
# MODELOS DE AFILIADOS
# -------------------------------------------------------------------

class Affiliate(models.Model):
    """
    Representa un afiliado que puede recomendar tus cursos/productos.
    Puede ser un usuario de tu plataforma o un externo.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="affiliate_profile",
        help_text="Usuario interno vinculado al afiliado (si aplica).",
    )
    name = models.CharField(
        max_length=255,
        help_text="Nombre del afiliado (por ejemplo: 'Blog Ingeniería XYZ').",
    )
    # Código único de afiliado (podría coincidir con un parámetro UTM)
    code = models.CharField(
        max_length=100,
        unique=True,
        help_text="Código único del afiliado (ej: 'INGENIERIA_XYZ'), usado para tracking.",
    )
    # Comisión en porcentaje: ejemplo, 10.00 significa 10%
    commission_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Porcentaje de comisión sobre el importe del pedido que se pagará al afiliado.",
    )
    commission_fixed_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        validators=[MinValueValidator(0)],
        help_text="Comisión fija por pedido (si se quiere usar en lugar del porcentaje). Ejemplo: 5.00 = 5€ por pedido.",
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Indica si el afiliado está activo.",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de alta del afiliado.",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="affiliates_created",
        help_text="Usuario administrador que dio de alta este afiliado.",
    )

    class Meta:
        verbose_name = "Affiliate"
        verbose_name_plural = "Affiliates"

    def __str__(self):
        return f"{self.name} ({self.code})"


class AffiliateClick(models.Model):
    """
    Registra un clic/visita atribuida a un afiliado.
    Esto te sirve para medir visitas, CTR, etc.
    """
    affiliate = models.ForeignKey(
        Affiliate,
        on_delete=models.CASCADE,
        related_name="clicks",
        help_text="Afiliado al que se atribuye este clic.",
    )
    # Identificador de sesión o similar (puedes enlazarlo con tu app de activity)
    session_id = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Identificador de sesión del usuario (para cruzar con datos de activity).",
    )
    # Datos opcionales como IP, user-agent, etc. Puedes ampliarlo luego.
    user_agent = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="User-Agent del navegador en el momento del clic (opcional).",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha y hora del clic.",
    )

    class Meta:
        verbose_name = "Affiliate Click"
        verbose_name_plural = "Affiliate Clicks"


class AffiliateCommission(models.Model):
    """
    Representa la comisión que se genera para un afiliado cuando se confirma un pedido.
    Se calcula normalmente como: total_pagado * comisión_afiliado.
    """
    affiliate = models.ForeignKey(
        Affiliate,
        on_delete=models.CASCADE,
        related_name="commissions",
        help_text="Afiliado que recibe la comisión.",
    )
    # Definimos este modelo más abajo, pero lo podemos referenciar por string
    # porque Order aún no está declarado.
    order = models.ForeignKey(
        "Order",
        on_delete=models.CASCADE,
        related_name="affiliate_commissions",
        help_text="Pedido asociado del que nace esta comisión.",
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Importe de la comisión generada.",
        validators=[MinValueValidator(0)],
    )
    is_paid = models.BooleanField(
        default=False,
        help_text="Indica si esta comisión ya ha sido liquidada al afiliado.",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de creación de la comisión.",
    )
    paid_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text="Fecha de pago de la comisión, si ya ha sido abonada.",
    )

    class Meta:
        verbose_name = "Affiliate Commission"
        verbose_name_plural = "Affiliate Commissions"

    def mark_as_paid(self):
        """Marca la comisión como pagada y registra la fecha."""
        self.is_paid = True
        self.paid_at = timezone.now()
        self.save(update_fields=["is_paid", "paid_at"])


# -------------------------------------------------------------------
# PEDIDOS Y LÍNEAS DE PEDIDO
# -------------------------------------------------------------------

class Order(models.Model):
    """
    Representa un pedido (carrito confirmado) realizado por un usuario.
    Se conecta con Stripe mediante IDs de PaymentIntent / CheckoutSession.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="orders",
        help_text="Usuario que realiza el pedido. Puede ser null si permites guest checkout.",
    )
    # Moneda del pedido
    currency = models.CharField(
        max_length=3,
        choices=CurrencyChoices.choices,
        default=CurrencyChoices.EUR,
        help_text="Moneda en la que se ha realizado el pago.",
    )
    # Importes sin impuestos / con impuestos, etc. Depende de cómo quieras gestionarlo.
    subtotal_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Importe total de las líneas de pedido antes de aplicar descuentos e impuestos.",
        validators=[MinValueValidator(0)],
    )
    discount_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Importe total descontado en el pedido.",
        validators=[MinValueValidator(0)],
    )
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Importe final a pagar tras descuentos (e impuestos si los aplicas aquí).",
        validators=[MinValueValidator(0)],
    )
    status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING,
        help_text="Estado actual del pago/pedido.",
    )
    # Referencias a Stripe (pueden ser opcionales hasta que se cree el checkout)
    stripe_payment_intent_id = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="ID del PaymentIntent en Stripe relacionado con este pedido.",
    )
    stripe_checkout_session_id = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="ID de la Checkout Session en Stripe.",
    )
    # Descuentos aplicados a este pedido (relación M2M con modelo intermedio)
    discounts = models.ManyToManyField(
        Discount,
        through="OrderDiscount",
        blank=True,
        related_name="orders",
        help_text="Descuentos aplicados al pedido.",
    )
    # Tracking de afiliados / referidos
    affiliate = models.ForeignKey(
        Affiliate,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="orders",
        help_text="Afiliado al que se atribuye este pedido (si procede).",
    )
    referrer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="referred_orders",
        help_text="Usuario que recomendó este pedido (referral).",
    )
    # UTM / tracking de marketing (también enlazable con tu app activity)
    utm_source = models.CharField(
        max_length=255,
        blank=True,
        help_text="UTM Source de la sesión, si existe.",
    )
    utm_medium = models.CharField(
        max_length=255,
        blank=True,
        help_text="UTM Medium de la sesión, si existe.",
    )
    utm_campaign = models.CharField(
        max_length=255,
        blank=True,
        help_text="UTM Campaign de la sesión, si existe.",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de creación del pedido.",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Fecha de última actualización del pedido.",
    )

    class Meta:
        verbose_name = "Order"
        verbose_name_plural = "Orders"
        ordering = ["-created_at"]  # Los pedidos más recientes primero

    def __str__(self):
        return f"Order #{self.pk} - {self.total_amount} {self.currency}"

    def mark_as_completed(self):
        """
        Marca el pedido como completado.
        Aquí podrías añadir lógica extra: activar acceso al curso, enviar emails, etc.
        """
        self.status = PaymentStatus.COMPLETED
        self.save(update_fields=["status"])

    def mark_as_failed(self):
        """Marca el pedido como fallido."""
        self.status = PaymentStatus.FAILED
        self.save(update_fields=["status"])

    def mark_as_refunded(self):
        """Marca el pedido como reembolsado."""
        self.status = PaymentStatus.REFUNDED
        self.save(update_fields=["status"])

    def update_status_from_payments(self): # Importante para PAGOS APLAZADOS
        """
        Recalcula el estado del pedido en función de los pagos asociados.
        - Si no hay pagos: PENDING
        - Si la suma de pagos COMPLETED es 0: PENDING
        - Si la suma es > 0 y < total_amount: PARTIALLY_PAID
        - Si la suma es >= total_amount: COMPLETED
        """
        completed_payments = self.payments.filter(status=PaymentStatus.COMPLETED)
        paid_amount = sum((p.amount for p in completed_payments), Decimal("0.00"))

        if paid_amount <= 0:
            new_status = PaymentStatus.PENDING
        elif paid_amount < self.total_amount:
            new_status = PaymentStatus.PARTIALLY_PAID
        else:
            new_status = PaymentStatus.COMPLETED

        if new_status != self.status:
            self.status = new_status
            self.save(update_fields=["status"])


class OrderItem(models.Model):
    """
    Representa una línea dentro de un pedido (un producto concreto, con su cantidad y precio).
    """
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
        help_text="Pedido al que pertenece esta línea.",
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="order_items",
        help_text="Producto comprado en esta línea.",
    )
    quantity = models.PositiveIntegerField(
        default=1,
        help_text="Cantidad de unidades compradas de este producto.",
        validators=[MinValueValidator(1)],
    )
    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Precio unitario del producto en el momento de la compra.",
        validators=[MinValueValidator(0)],
    )
    line_subtotal = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Subtotal sin descuentos (unit_price * quantity).",
        validators=[MinValueValidator(0)],
    )
    line_discount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Descuento aplicado específicamente a esta línea (si aplica).",
        validators=[MinValueValidator(0)],
    )
    line_total = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Total final de la línea tras el descuento.",
        validators=[MinValueValidator(0)],
    )

    class Meta:
        verbose_name = "Order Item"
        verbose_name_plural = "Order Items"

    def __str__(self):
        return f"{self.product} x {self.quantity} (Order #{self.order_id})"


class OrderDiscount(models.Model):
    """
    Relación intermedia entre Order y Discount.
    Permite registrar exactamente cuánto se ha aplicado de cada descuento.
    """
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="order_discounts",
        help_text="Pedido al que se aplica este descuento.",
    )
    discount = models.ForeignKey(
        Discount,
        on_delete=models.PROTECT,
        related_name="order_discounts",
        help_text="Descuento aplicado.",
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Importe que ha restado este descuento al pedido.",
        validators=[MinValueValidator(0)],
    )
    applied_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha en la que se aplicó el descuento al pedido.",
    )

    class Meta:
        verbose_name = "Order Discount"
        verbose_name_plural = "Order Discounts"


# -------------------------------------------------------------------
# PAGOS / TRANSACCIONES INDIVIDUALES
# -------------------------------------------------------------------

class Payment(models.Model):
    """
    Representa un intento de pago o una transacción concreta.
    Útil si quieres guardar varios intentos (reintentos) por un mismo pedido.
    """
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="payments",
        help_text="Pedido asociado a este pago.",
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Importe de este intento de pago.",
        validators=[MinValueValidator(0)],
    )
    currency = models.CharField(
        max_length=3,
        choices=CurrencyChoices.choices,
        default=CurrencyChoices.EUR,
        help_text="Moneda utilizada en este pago.",
    )
    status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING,
        help_text="Estado concreto de este intento de pago.",
    )
    # IDs de Stripe relacionados con este intento
    stripe_payment_intent_id = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="PaymentIntent ID de Stripe para este intento.",
    )
    stripe_charge_id = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Charge ID de Stripe, si está disponible.",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de creación del registro de pago.",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Fecha de última actualización del pago.",
    )

    # Pagos aplazados:
    installment_number = models.PositiveIntegerField(
        blank=True,
        null=True,
        help_text="Número de plazo (1, 2, 3...) si este pago forma parte de un pago a plazos.",
    )
    total_installments = models.PositiveIntegerField(
        blank=True,
        null=True,
        help_text="Número total de plazos acordados para este pedido (ej: 3).",
    )
    due_date = models.DateField(
        blank=True,
        null=True,
        help_text="Fecha de vencimiento de este plazo (si se ha definido un calendario de pagos).",
    )

    class Meta:
        verbose_name = "Payment"
        verbose_name_plural = "Payments"

    def __str__(self):
        return f"Payment #{self.pk} for Order #{self.order_id} - {self.amount} {self.currency}"


class Refund(models.Model):
    """
    Representa un reembolso (total o parcial) de un Payment.
    """
    payment = models.ForeignKey(
        Payment,
        on_delete=models.CASCADE,
        related_name="refunds",
        help_text="Pago al que se asocia este reembolso.",
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Importe reembolsado.",
        validators=[MinValueValidator(0)],
    )
    reason = models.CharField(
        max_length=255,
        blank=True,
        help_text="Motivo del reembolso (opcional).",
    )
    stripe_refund_id = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="ID del reembolso en Stripe.",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha en la que se generó el reembolso.",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="refunds_created",
        help_text="Usuario administrador que creó este reembolso.",
    )


    class Meta:
        verbose_name = "Refund"
        verbose_name_plural = "Refunds"

    def __str__(self):
        return f"Refund #{self.pk} - {self.amount} ({self.reason})"
