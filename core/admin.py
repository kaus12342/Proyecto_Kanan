from django import forms
from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from .models import (
    Alert,
    Category,
    ClimaDesastresGuide,
    DirectoryContact,
    EmergencyLine,
    FaunaPonzonosaGuide,
    Guide,
    GuidePhase,
    GuideStep,
    GuideSymptom,
    GuideWarning,
    PreparacionGuide,
    PrimerosAuxiliosGuide,
    Shelter,
)
from .templatetags.core_tags import ICONS

admin.site.site_header = "Kanán · Administración"
admin.site.site_title = "Kanán"
admin.site.index_title = "Contenido de emergencia"
admin.site.empty_value_display = "—"

ICON_LABELS = {
    "shield-plus": "Escudo con cruz",
    "shield-check": "Escudo verificado",
    "siren": "Sirena de emergencia",
    "phone": "Teléfono",
    "phone-call": "Llamada",
    "alert-triangle": "Alerta / precaución",
    "bug": "Insecto / fauna",
    "waves": "Olas / inundación",
    "heart-pulse": "Pulso / corazón",
    "wind": "Viento / aire",
    "users": "Comunidad",
    "cloud-off": "Sin conexión",
    "cloud-check": "Respaldo listo",
    "database": "Base de datos local",
    "map-pin": "Ubicación",
    "hospital": "Hospital",
    "flame": "Fuego",
    "radio": "Radio",
    "backpack": "Mochila",
    "clock": "Reloj / horario",
    "droplet": "Gota / sangre",
    "snowflake": "Frío",
    "camera": "Cámara",
    "ban": "Prohibido",
    "info": "Información",
    "wifi-off": "Sin wifi",
    "smartphone": "Teléfono móvil",
    "battery": "Batería",
    "medical-cross": "Cruz médica",
    "syringe": "Jeringa / antídoto",
    "home": "Casa / refugio",
    "list-checks": "Lista de pasos",
    "signal": "Señal",
    "bolt": "Rayo / rápido",
    "book-open": "Guía abierta",
    "download": "Descargar",
    "refresh": "Actualizar",
    "arrow-left": "Flecha izquierda",
    "arrow-right": "Flecha derecha",
    "chevron-right": "Flecha lateral",
    "chevron-down": "Flecha hacia abajo",
    "check": "Palomita",
    "check-circle": "Círculo verificado",
    "search": "Lupa",
    "x": "Cerrar",
    "trash": "Basura / eliminar",
}

ICON_CHOICES = [("", "Sin icono (escudo por defecto)")] + [
    (name, ICON_LABELS.get(name, name)) for name in sorted(ICONS)
]


class IconChoiceAdminMixin:
    """Convierte el campo de icono en una lista para evitar errores de escritura."""

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if db_field.name == "icon":
            kwargs["widget"] = forms.Select(choices=ICON_CHOICES)
            kwargs["required"] = False
        return super().formfield_for_dbfield(db_field, request, **kwargs)


# ---------------------------------------------------------------------------
# Inlines: todo lo que compone una guía se edita en la misma pantalla.
# ---------------------------------------------------------------------------


class GuidePhaseInline(admin.TabularInline):
    model = GuidePhase
    extra = 0
    fields = ("order", "slug", "label", "short_label")
    ordering = ("order",)
    verbose_name_plural = "Fases (solo contingencias: antes / durante / después)"


class GuideStepInline(admin.StackedInline):
    model = GuideStep
    extra = 0
    fields = (
        "order",
        "phase",
        "kicker",
        "title",
        "icon",
        "body",
        "confirm_label",
        "is_critical",
    )
    ordering = ("order",)
    verbose_name_plural = "Pasos de la guía"


class GuideWarningInline(admin.TabularInline):
    model = GuideWarning
    extra = 0
    fields = ("order", "text")
    ordering = ("order",)
    verbose_name_plural = "Lo que NO se debe hacer"


class GuideSymptomInline(admin.TabularInline):
    model = GuideSymptom
    extra = 0
    fields = ("order", "text")
    ordering = ("order",)
    verbose_name_plural = "Señales de alarma"


# ---------------------------------------------------------------------------
# Guía base (todas las categorías juntas)
# ---------------------------------------------------------------------------


@admin.register(Guide)
class GuideAdmin(IconChoiceAdminMixin, admin.ModelAdmin):
    list_display = (
        "title",
        "category",
        "risk",
        "kind",
        "steps_total",
        "is_featured",
        "order",
        "updated_at",
    )
    list_filter = ("category", "risk", "kind", "is_featured")
    list_editable = ("is_featured", "order")
    search_fields = ("title", "summary", "keywords", "slug", "category__name")
    prepopulated_fields = {"slug": ("title",)}
    autocomplete_fields = ("antidote_contact",)
    readonly_fields = ("created_at", "updated_at", "preview_link")
    date_hierarchy = "updated_at"
    save_on_top = True
    list_per_page = 25
    inlines = [
        GuidePhaseInline,
        GuideStepInline,
        GuideWarningInline,
        GuideSymptomInline,
    ]
    fieldsets = (
        (
            "1. Identidad de la guía",
            {
                "description": (
                    "El título, el resumen y las palabras clave son lo que aparece "
                    "en las tarjetas y en el buscador de la app."
                ),
                "fields": (
                    "title",
                    "slug",
                    "subtitle",
                    "category",
                    "kind",
                    "risk",
                    "icon",
                    "summary",
                    "keywords",
                    "is_featured",
                    "order",
                ),
            },
        ),
        (
            "2. Aviso y llamada",
            {
                "description": (
                    "El aviso se muestra en un recuadro destacado antes de los pasos. "
                    "El número se usa en el botón de llamada al final de la guía; "
                    "si lo dejas vacío se usa la línea principal (911)."
                ),
                "fields": ("critical_note", "call_label", "call_number"),
            },
        ),
        (
            "3. Antídoto o tratamiento específico",
            {
                "description": "Opcional. Se muestra después de las señales de alarma.",
                "fields": (
                    "antidote_title",
                    "antidote_note",
                    "antidote_stock",
                    "antidote_contact",
                ),
                "classes": ("collapse",),
            },
        ),
        (
            "4. Cómo se ve en la app",
            {
                "description": "Abre la guía publicada para revisarla tal como la ve la comunidad.",
                "fields": ("preview_link",),
            },
        ),
        (
            "5. Fechas",
            {"fields": ("created_at", "updated_at"), "classes": ("collapse",)},
        ),
    )

    @admin.display(description="Pasos")
    def steps_total(self, obj):
        return obj.steps.count()

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        field = super().formfield_for_dbfield(db_field, request, **kwargs)
        placeholders = {
            "title": "Ej. Picadura de alacrán",
            "subtitle": "Ej. Centruroides",
            "summary": "Una frase clara: qué hacer y qué no hacer.",
            "keywords": "alacrán, picadura, veneno, antídoto",
            "critical_note": "Aviso breve. Acepta **negritas**.",
            "call_label": "Ej. Llamar al 911",
            "call_number": "Ej. 911 o 555-0119",
            "antidote_stock": "Ej. Confirmar por teléfono",
        }
        if db_field.name == "summary":
            field.widget = forms.Textarea(
                attrs={"rows": 3, "maxlength": db_field.max_length}
            )
        if db_field.name in placeholders:
            field.widget.attrs.setdefault("placeholder", placeholders[db_field.name])
        return field

    @admin.display(description="Enlace público")
    def preview_link(self, obj):
        if not obj or not obj.pk:
            return "Guarda la guía para poder abrirla en la app."
        return format_html(
            '<a class="button" href="{}" target="_blank" rel="noopener">'
            "Abrir en la app ↗</a>",
            obj.get_absolute_url(),
        )


# ---------------------------------------------------------------------------
# Una sección del admin por categoría, con filtros propios.
# ---------------------------------------------------------------------------


class CategoryGuideAdmin(GuideAdmin):
    """Muestra y crea únicamente guías de una categoría."""

    category_slug = ""
    category_name = ""
    category_icon = "shield"
    category_accent = "slate"
    category_order = 99

    list_display = (
        "title",
        "risk",
        "kind",
        "steps_total",
        "is_featured",
        "order",
        "updated_at",
    )
    list_filter = ("risk", "kind", "is_featured")

    def get_category(self):
        category, _ = Category.objects.get_or_create(
            slug=self.category_slug,
            defaults={
                "name": self.category_name,
                "icon": self.category_icon,
                "accent": self.category_accent,
                "order": self.category_order,
            },
        )
        return category

    def get_queryset(self, request):
        return super().get_queryset(request).filter(category__slug=self.category_slug)

    def get_fieldsets(self, request, obj=None):
        """La categoría queda fija: no se muestra en el formulario."""
        fieldsets = []
        for title, options in super().get_fieldsets(request, obj):
            options = dict(options)
            options["fields"] = tuple(field for field in options["fields"] if field != "category")
            if options["fields"]:
                fieldsets.append((title, options))
        return fieldsets

    def save_model(self, request, obj, form, change):
        if not obj.category_id:
            obj.category = self.get_category()
        super().save_model(request, obj, form, change)


@admin.register(FaunaPonzonosaGuide)
class FaunaPonzonosaGuideAdmin(CategoryGuideAdmin):
    category_slug = "fauna"
    category_name = "Fauna ponzoñosa"
    category_icon = "bug"
    category_accent = "red"
    category_order = 1


@admin.register(ClimaDesastresGuide)
class ClimaDesastresGuideAdmin(CategoryGuideAdmin):
    category_slug = "clima"
    category_name = "Clima y desastres"
    category_icon = "waves"
    category_accent = "blue"
    category_order = 2


@admin.register(PrimerosAuxiliosGuide)
class PrimerosAuxiliosGuideAdmin(CategoryGuideAdmin):
    category_slug = "primeros-auxilios"
    category_name = "Primeros auxilios"
    category_icon = "heart-pulse"
    category_accent = "red"
    category_order = 3


@admin.register(PreparacionGuide)
class PreparacionGuideAdmin(CategoryGuideAdmin):
    category_slug = "preparacion"
    category_name = "Preparación"
    category_icon = "backpack"
    category_accent = "green"
    category_order = 4


# ---------------------------------------------------------------------------
# Resto del contenido
# ---------------------------------------------------------------------------


@admin.register(Category)
class CategoryAdmin(IconChoiceAdminMixin, admin.ModelAdmin):
    list_display = ("name", "slug", "guide_count", "accent", "icon", "order")
    list_editable = ("order",)
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)
    fieldsets = (
        (
            "Identidad de la categoría",
            {
                "description": (
                    "El nombre y el color agrupan las guías en el inicio. "
                    "El identificador se usa en la URL del filtro."
                ),
                "fields": ("name", "slug", "accent", "icon", "description", "order"),
            },
        ),
    )

    @admin.display(description="Guías")
    def guide_count(self, obj):
        count = obj.guides.count()
        url = reverse("admin:core_guide_changelist") + f"?category__id__exact={obj.pk}"
        return format_html(
            '<a href="{}">{} guía{}</a>', url, count, "" if count == 1 else "s"
        )


@admin.register(DirectoryContact)
class DirectoryContactAdmin(IconChoiceAdminMixin, admin.ModelAdmin):
    list_display = ("name", "phone", "tag", "accent", "available_24h", "order")
    list_filter = ("accent", "available_24h")
    list_editable = ("order", "available_24h")
    search_fields = ("name", "role", "phone", "description", "tag")
    fieldsets = (
        (
            "Contacto",
            {
                "description": (
                    "Aparece en el directorio con un botón de llamada directa. "
                    "Verifica el número antes de publicarlo."
                ),
                "fields": ("name", "role", "tag", "phone", "description"),
            },
        ),
        (
            "Ubicación y horario",
            {"fields": ("address", "distance", "hours", "available_24h")},
        ),
        ("Apariencia", {"fields": ("accent", "icon", "order")}),
    )


@admin.register(EmergencyLine)
class EmergencyLineAdmin(admin.ModelAdmin):
    list_display = ("label", "number", "is_primary", "order")
    list_editable = ("is_primary", "order")
    search_fields = ("label", "number")
    fieldsets = (
        (
            "Línea de emergencia",
            {
                "description": (
                    "La línea marcada como principal alimenta el botón SOS del inicio "
                    "y el botón de llamada de las guías que no tienen número propio."
                ),
                "fields": ("label", "number", "description", "is_primary", "order"),
            },
        ),
    )


@admin.register(Shelter)
class ShelterAdmin(admin.ModelAdmin):
    list_display = ("name", "distance", "elevation", "is_open", "order")
    list_filter = ("is_open",)
    list_editable = ("is_open", "order")
    search_fields = ("name", "address", "notes")
    fieldsets = (
        (
            "Refugio",
            {
                "description": (
                    "Los refugios abiertos se cuentan en el inicio y aparecen en el "
                    "directorio. Actualiza el estado cuando cambie la contingencia."
                ),
                "fields": ("name", "address", "elevation", "distance", "notes", "phone"),
            },
        ),
        ("Estado", {"fields": ("is_open", "order")}),
    )


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ("title", "level", "is_active", "updated_at")
    list_filter = ("level", "is_active")
    list_editable = ("is_active",)
    search_fields = ("title", "message")
    fieldsets = (
        (
            "Alerta comunitaria",
            {
                "description": (
                    "Se muestra como banner en la parte superior de todas las páginas. "
                    "Desactívala cuando pase la contingencia."
                ),
                "fields": ("title", "message", "level", "is_active"),
            },
        ),
        ("Enlace opcional", {"fields": ("link_label", "link_url")}),
    )
