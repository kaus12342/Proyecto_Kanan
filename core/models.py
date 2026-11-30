import re

from django.db import models
from django.urls import reverse


ACCENTS = [
    ("red", "Rojo / emergencia"),
    ("blue", "Azul / información"),
    ("green", "Verde / seguro"),
    ("amber", "Ámbar / precaución"),
    ("slate", "Gris / comunidad"),
]

RISK_LEVELS = [
    ("critical", "Crítico"),
    ("high", "Urgente"),
    ("moderate", "Precaución"),
    ("info", "Información"),
]

GUIDE_KINDS = [
    ("first_aid", "Atención inmediata"),
    ("contingency", "Contingencia"),
    ("preparation", "Preparación"),
]


class Category(models.Model):
    name = models.CharField("nombre", max_length=60)
    slug = models.SlugField("identificador", max_length=60, unique=True)
    icon = models.CharField("icono", max_length=40, default="shield")
    accent = models.CharField("color", max_length=10, choices=ACCENTS, default="red")
    description = models.CharField("descripción", max_length=160, blank=True)
    order = models.PositiveSmallIntegerField("orden", default=0)

    class Meta:
        verbose_name = "categoría"
        verbose_name_plural = "categorías"
        ordering = ["order", "name"]

    def __str__(self):
        return self.name


class DirectoryContact(models.Model):
    name = models.CharField("nombre", max_length=100)
    role = models.CharField("función", max_length=120, blank=True)
    description = models.TextField("descripción", blank=True)
    phone = models.CharField("teléfono", max_length=40)
    tag = models.CharField("etiqueta", max_length=60, blank=True)
    accent = models.CharField("color", max_length=10, choices=ACCENTS, default="blue")
    icon = models.CharField("icono", max_length=40, default="phone")
    address = models.CharField("dirección", max_length=160, blank=True)
    distance = models.CharField("distancia", max_length=40, blank=True)
    hours = models.CharField("horario", max_length=80, blank=True)
    available_24h = models.BooleanField("disponible 24 h", default=False)
    order = models.PositiveSmallIntegerField("orden", default=0)
    updated_at = models.DateTimeField("actualizado", auto_now=True)

    class Meta:
        verbose_name = "contacto del directorio"
        verbose_name_plural = "contactos del directorio"
        ordering = ["order", "name"]

    def __str__(self):
        return f"{self.name} · {self.phone}"

    @property
    def tel(self):
        """Número listo para un enlace tel: (conserva un + inicial)."""
        digits = re.sub(r"[^\d+]", "", self.phone)
        return digits


class Guide(models.Model):
    category = models.ForeignKey(
        Category, verbose_name="categoría", on_delete=models.PROTECT, related_name="guides"
    )
    title = models.CharField("título", max_length=100)
    slug = models.SlugField("identificador", max_length=100, unique=True)
    subtitle = models.CharField("subtítulo", max_length=120, blank=True)
    summary = models.CharField("resumen", max_length=260, blank=True)
    kind = models.CharField("tipo", max_length=20, choices=GUIDE_KINDS, default="first_aid")
    risk = models.CharField("nivel de riesgo", max_length=20, choices=RISK_LEVELS, default="high")
    icon = models.CharField("icono", max_length=40, default="medical-cross")
    keywords = models.CharField(
        "palabras clave", max_length=260, blank=True, help_text="Separadas por comas."
    )
    critical_note = models.TextField(
        "aviso inicial",
        blank=True,
        help_text="Banner ámbar que aparece arriba de los pasos. Acepta **texto en negritas**.",
    )
    antidote_title = models.CharField("antídoto / tratamiento", max_length=140, blank=True)
    antidote_note = models.TextField("nota del antídoto", blank=True)
    antidote_stock = models.CharField("estado del suministro", max_length=100, blank=True)
    antidote_contact = models.ForeignKey(
        DirectoryContact,
        verbose_name="dónde conseguirlo",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="antidote_guides",
    )
    call_label = models.CharField("texto del botón de llamada", max_length=100, blank=True)
    call_number = models.CharField("número de emergencia de la guía", max_length=40, blank=True)
    is_featured = models.BooleanField("destacada en el inicio", default=False)
    order = models.PositiveSmallIntegerField("orden", default=0)
    created_at = models.DateTimeField("creada", auto_now_add=True)
    updated_at = models.DateTimeField("actualizada", auto_now=True)

    class Meta:
        verbose_name = "guía"
        verbose_name_plural = "Todas las guías"
        ordering = ["order", "title"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("core:guide_detail", args=[self.slug])

    @property
    def risk_label(self):
        return dict(RISK_LEVELS).get(self.risk, self.risk)

    @property
    def tel(self):
        return re.sub(r"[^\d+]", "", self.call_number)


class GuidePhase(models.Model):
    guide = models.ForeignKey(Guide, verbose_name="guía", on_delete=models.CASCADE, related_name="phases")
    slug = models.SlugField("identificador", max_length=40)
    label = models.CharField("nombre", max_length=40)
    short_label = models.CharField("nombre corto", max_length=30, blank=True)
    order = models.PositiveSmallIntegerField("orden", default=0)

    class Meta:
        verbose_name = "fase"
        verbose_name_plural = "fases"
        ordering = ["order"]
        unique_together = [("guide", "slug")]

    def __str__(self):
        return f"{self.guide.title} · {self.label}"


class GuideStep(models.Model):
    guide = models.ForeignKey(Guide, verbose_name="guía", on_delete=models.CASCADE, related_name="steps")
    phase = models.ForeignKey(
        GuidePhase,
        verbose_name="fase",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="steps",
    )
    order = models.PositiveSmallIntegerField("orden", default=0)
    kicker = models.CharField("etiqueta", max_length=60, blank=True)
    title = models.CharField("título del paso", max_length=140)
    body = models.TextField("instrucciones", help_text="Acepta **texto en negritas**.")
    icon = models.CharField("icono", max_length=40, default="check-circle")
    confirm_label = models.CharField(
        "texto para confirmar", max_length=100, blank=True, help_text="Si se deja vacío, el paso no tiene casilla."
    )
    is_critical = models.BooleanField("paso crítico", default=False)

    class Meta:
        verbose_name = "paso"
        verbose_name_plural = "pasos"
        ordering = ["order"]

    def __str__(self):
        return f"{self.order:02d} · {self.title}"


class GuideWarning(models.Model):
    guide = models.ForeignKey(Guide, verbose_name="guía", on_delete=models.CASCADE, related_name="warnings")
    order = models.PositiveSmallIntegerField("orden", default=0)
    text = models.CharField("texto", max_length=200)

    class Meta:
        verbose_name = "advertencia (no hacer)"
        verbose_name_plural = "advertencias (no hacer)"
        ordering = ["order"]

    def __str__(self):
        return self.text


class GuideSymptom(models.Model):
    guide = models.ForeignKey(Guide, verbose_name="guía", on_delete=models.CASCADE, related_name="symptoms")
    order = models.PositiveSmallIntegerField("orden", default=0)
    text = models.CharField("texto", max_length=200)

    class Meta:
        verbose_name = "signo de alarma"
        verbose_name_plural = "signos de alarma"
        ordering = ["order"]

    def __str__(self):
        return self.text


class EmergencyLine(models.Model):
    label = models.CharField("nombre", max_length=80)
    number = models.CharField("número", max_length=40)
    description = models.CharField("descripción", max_length=160, blank=True)
    is_primary = models.BooleanField("línea principal (SOS)", default=False)
    order = models.PositiveSmallIntegerField("orden", default=0)

    class Meta:
        verbose_name = "línea de emergencia"
        verbose_name_plural = "líneas de emergencia"
        ordering = ["order", "label"]

    def __str__(self):
        return f"{self.label} · {self.number}"

    @property
    def tel(self):
        return re.sub(r"[^\d+]", "", self.number)


class Shelter(models.Model):
    name = models.CharField("nombre", max_length=120)
    address = models.CharField("dirección", max_length=180, blank=True)
    elevation = models.CharField("elevación", max_length=40, blank=True)
    distance = models.CharField("distancia", max_length=40, blank=True)
    notes = models.CharField("notas", max_length=200, blank=True)
    phone = models.CharField("teléfono", max_length=40, blank=True)
    is_open = models.BooleanField("abierto", default=True)
    order = models.PositiveSmallIntegerField("orden", default=0)

    class Meta:
        verbose_name = "refugio"
        verbose_name_plural = "refugios"
        ordering = ["order", "name"]

    def __str__(self):
        return self.name


class Alert(models.Model):
    LEVELS = [
        ("info", "Información"),
        ("warning", "Advertencia"),
        ("critical", "Crítica"),
    ]
    title = models.CharField("título", max_length=120)
    message = models.TextField("mensaje")
    level = models.CharField("nivel", max_length=10, choices=LEVELS, default="info")
    link_label = models.CharField("texto del enlace", max_length=60, blank=True)
    link_url = models.CharField("enlace", max_length=200, blank=True)
    is_active = models.BooleanField("activa", default=True)
    created_at = models.DateTimeField("creada", auto_now_add=True)
    updated_at = models.DateTimeField("actualizada", auto_now=True)

    class Meta:
        verbose_name = "alerta comunitaria"
        verbose_name_plural = "alertas comunitarias"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


# --- Vistas proxy para administrar cada categoría por separado -------------
# No crean tablas nuevas: son la misma guía vista desde el admin con un filtro
# fijo. Así el panel muestra "Fauna ponzoñosa", "Clima y desastres",
# "Primeros auxilios" y "Preparación" como secciones independientes.


class FaunaPonzonosaGuide(Guide):
    class Meta:
        proxy = True
        verbose_name = "guía de fauna ponzoñosa"
        verbose_name_plural = "Fauna ponzoñosa"


class ClimaDesastresGuide(Guide):
    class Meta:
        proxy = True
        verbose_name = "guía de clima y desastres"
        verbose_name_plural = "Clima y desastres"


class PrimerosAuxiliosGuide(Guide):
    class Meta:
        proxy = True
        verbose_name = "guía de primeros auxilios"
        verbose_name_plural = "Primeros auxilios"


class PreparacionGuide(Guide):
    class Meta:
        proxy = True
        verbose_name = "guía de preparación"
        verbose_name_plural = "Preparación"
