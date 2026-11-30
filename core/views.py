"""Vistas de Kanán. Todas las páginas críticas se renderizan en el servidor
para que el service worker las guarde tal cual y funcionen sin conexión."""

import json
from datetime import datetime, timezone as dt_timezone
from pathlib import Path

from django.db.models import Max, Q
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.cache import cache_control
from django.views.decorators.http import require_GET

from .models import (
    Alert,
    Category,
    DirectoryContact,
    EmergencyLine,
    Guide,
    Shelter,
)

APP_DIR = Path(__file__).resolve().parent
BASE_DIR = APP_DIR.parent
STATIC_DIR = BASE_DIR / "static" / "core"


def last_content_update():
    dates = [
        Guide.objects.aggregate(value=Max("updated_at"))["value"],
        DirectoryContact.objects.aggregate(value=Max("updated_at"))["value"],
        Alert.objects.aggregate(value=Max("updated_at"))["value"],
    ]
    dates = [date for date in dates if date]
    if not dates:
        return datetime(2026, 1, 1, tzinfo=dt_timezone.utc)
    return max(dates)


def base_context(nav_active):
    return {
        "nav_active": nav_active,
        "primary_line": EmergencyLine.objects.filter(is_primary=True).first()
        or EmergencyLine.objects.first(),
        "active_alert": Alert.objects.filter(is_active=True).first(),
        "guide_total": Guide.objects.count(),
        "contact_total": DirectoryContact.objects.count(),
        "last_content_update": last_content_update(),
    }


@require_GET
@cache_control(no_cache=True)
def dashboard(request):
    featured = (
        Guide.objects.filter(is_featured=True)
        .select_related("category")
        .prefetch_related("steps", "warnings")
        .first()
    )
    if featured is None:
        featured = Guide.objects.select_related("category").prefetch_related("steps", "warnings").first()

    context = base_context("sos")
    context.update(
        {
            "categories": Category.objects.prefetch_related("guides")[:4],
            "featured": featured,
            "featured_steps": list(featured.steps.all()[:2]) if featured else [],
            "featured_warning": featured.warnings.first() if featured else None,
            "emergency_lines": EmergencyLine.objects.all()[:3],
            "shelter_count": Shelter.objects.filter(is_open=True).count(),
        }
    )
    return render(request, "core/dashboard.html", context)


@require_GET
@cache_control(no_cache=True)
def guide_list(request):
    query = request.GET.get("q", "").strip()
    category_slug = request.GET.get("categoria", "").strip()

    guides = Guide.objects.select_related("category").prefetch_related("steps")
    if query:
        for term in query.split():
            guides = guides.filter(
                Q(title__icontains=term)
                | Q(subtitle__icontains=term)
                | Q(summary__icontains=term)
                | Q(keywords__icontains=term)
                | Q(category__name__icontains=term)
            )
    if category_slug:
        guides = guides.filter(category__slug=category_slug)

    categories = Category.objects.all()
    active_category = next((cat for cat in categories if cat.slug == category_slug), None)

    context = base_context("guias")
    context.update(
        {
            "guides": guides,
            "categories": categories,
            "query": query,
            "active_category": active_category,
            "result_count": guides.count(),
        }
    )
    return render(request, "core/guide_list.html", context)


@require_GET
@cache_control(no_cache=True)
def guide_detail(request, slug):
    guide = get_object_or_404(
        Guide.objects.select_related("category", "antidote_contact").prefetch_related(
            "phases", "steps", "warnings", "symptoms"
        ),
        slug=slug,
    )

    phases = list(guide.phases.all())
    requested_phase = request.GET.get("fase", "").strip()
    active_phase = None
    if phases:
        active_phase = next((phase for phase in phases if phase.slug == requested_phase), phases[0])

    steps = list(guide.steps.all())
    grouped_steps = []
    if phases:
        for phase in phases:
            grouped_steps.append((phase, [step for step in steps if step.phase_id == phase.id]))
    else:
        grouped_steps.append((None, steps))

    primary = EmergencyLine.objects.filter(is_primary=True).first()
    call_number = guide.call_number or (primary.number if primary else "911")
    call_label = guide.call_label or f"Llamar al {call_number}"

    related = (
        Guide.objects.filter(category=guide.category)
        .exclude(pk=guide.pk)
        .select_related("category")
        .prefetch_related("steps")[:3]
    )

    context = base_context("guias")
    context.update(
        {
            "guide": guide,
            "phases": phases,
            "active_phase": active_phase,
            "grouped_steps": grouped_steps,
            "step_total": len([step for step in steps if step.confirm_label]),
            "related_guides": related,
            "call_number": call_number,
            "call_label": call_label,
        }
    )
    return render(request, "core/guide_detail.html", context)


@require_GET
@cache_control(no_cache=True)
def directory(request):
    context = base_context("directorio")
    context.update(
        {
            "contacts": DirectoryContact.objects.all(),
            "shelters": Shelter.objects.all(),
            "emergency_lines": EmergencyLine.objects.all(),
        }
    )
    return render(request, "core/directory.html", context)


@require_GET
@cache_control(no_cache=True)
def offline(request):
    context = base_context("offline")
    context.update(
        {
            "guides": Guide.objects.select_related("category").all(),
            "shelters": Shelter.objects.all(),
            "shelter_count": Shelter.objects.count(),
            "emergency_lines": EmergencyLine.objects.all(),
        }
    )
    return render(request, "core/offline.html", context)


@require_GET
@cache_control(no_cache=True)
def offline_fallback(request):
    context = base_context("offline")
    return render(request, "core/offline_fallback.html", context)


@require_GET
def search_index(request):
    guides = Guide.objects.select_related("category").all()
    payload = {
        "generated_at": timezone.now().isoformat(),
        "count": guides.count(),
        "guides": [
            {
                "title": guide.title,
                "subtitle": guide.subtitle,
                "summary": guide.summary,
                "url": guide.get_absolute_url(),
                "category": guide.category.name,
                "accent": guide.category.accent,
                "risk": guide.risk,
                "risk_label": guide.risk_label,
                "icon": guide.icon,
                "keywords": guide.keywords,
                "search": " ".join(
                    [
                        guide.title,
                        guide.subtitle,
                        guide.summary,
                        guide.keywords,
                        guide.category.name,
                    ]
                ).lower(),
            }
            for guide in guides
        ],
    }
    response = JsonResponse(payload, json_dumps_params={"ensure_ascii": False})
    response["Cache-Control"] = "public, max-age=300"
    return response


@require_GET
def offline_manifest(request):
    items = [
        {"url": reverse("core:dashboard"), "title": "Inicio y SOS", "kind": "page"},
        {"url": reverse("core:guide_list"), "title": "Todas las guías", "kind": "page"},
        {"url": reverse("core:directory"), "title": "Directorio local", "kind": "page"},
        {"url": reverse("core:offline"), "title": "Centro offline", "kind": "page"},
        {"url": reverse("core:offline_fallback"), "title": "Página sin conexión", "kind": "page"},
        {"url": reverse("core:search_index"), "title": "Índice de búsqueda", "kind": "data"},
    ]
    for guide in Guide.objects.select_related("category").all():
        items.append(
            {
                "url": guide.get_absolute_url(),
                "title": guide.title,
                "kind": "guide",
                "category": guide.category.name,
            }
        )

    version = last_content_update().isoformat()
    payload = {
        "version": version,
        "generated_at": timezone.now().isoformat(),
        "count": len(items),
        "items": items,
        "urls": [item["url"] for item in items],
    }
    response = JsonResponse(payload, json_dumps_params={"ensure_ascii": False})
    response["Cache-Control"] = "public, max-age=60"
    return response


@require_GET
def service_worker(request):
    path = STATIC_DIR / "js" / "sw.js"
    if not path.exists():
        raise Http404("Service worker no encontrado")
    response = HttpResponse(path.read_text(encoding="utf-8"), content_type="application/javascript")
    # Permite controlar todo el sitio aunque el archivo viva en /static/.
    response["Service-Worker-Allowed"] = "/"
    response["Cache-Control"] = "no-cache, no-store, must-revalidate"
    return response


@require_GET
def web_manifest(request):
    path = STATIC_DIR / "manifest.webmanifest"
    if not path.exists():
        raise Http404("Manifiesto no encontrado")
    data = json.loads(path.read_text(encoding="utf-8"))
    response = JsonResponse(data, json_dumps_params={"ensure_ascii": False})
    response["Content-Type"] = "application/manifest+json"
    response["Cache-Control"] = "public, max-age=3600"
    return response


@require_GET
def not_found(request, exception=None):
    context = base_context("")
    return render(request, "core/404.html", context, status=404)
