from django.db import models

# ----------------------------------------
# Modelo general de producto (algo que puede venderse)
# ----------------------------------------
class Product(models.Model):
    # Tipos de producto que la plataforma puede manejar
    PRODUCT_TYPES = [
        ('course', 'Course'),               # Curso digital (con lecciones)
        ('ebook', 'E-book'),                # Libro descargable en PDF, EPUB, etc.
        ('physical_book', 'Physical Book'), # Libro físico que se envía al domicilio
        ('template', 'Template'),           # Plantilla descargable (Notion, Excel, etc.)
        ('mentorship', 'Mentorship'),       # Acompañamiento personalizado
        ('bundle', 'Bundle'),               # Combinación de varios productos
    ]

    title = models.CharField(max_length=200)  # Título del producto visible al usuario
    description = models.TextField(blank=True)  # Descripción extensa (HTML o markdown permitido)
    type = models.CharField(max_length=20, choices=PRODUCT_TYPES)  # Tipo de producto, controlado por el sistema
    price = models.DecimalField(max_digits=8, decimal_places=2)  # Precio con decimales (hasta 999999.99)

    is_active = models.BooleanField(default=True)  # Si está publicado y visible en la tienda
    downloadable = models.BooleanField(default=False)  # Si el usuario puede descargar el contenido (PDF, plantilla...)
    requires_shipping = models.BooleanField(default=False)  # Si requiere dirección física de envío (libros, kits...)

    thumbnail = models.ImageField(
        upload_to='product_thumbnails/',  # Carpeta dentro de media/
        blank=True,
        null=True
    )  # Imagen destacada del producto

    # Relación consigo mismo para bundles: un producto puede incluir otros productos
    components = models.ManyToManyField(
        'self',
        blank=True,
        symmetrical=False,
        related_name='included_in'  # Acceso inverso: en qué bundles aparece este producto
    )

    created_at = models.DateTimeField(auto_now_add=True)  # Fecha automática de creación

    def __str__(self):
        return f"{self.title} ({self.type})"
