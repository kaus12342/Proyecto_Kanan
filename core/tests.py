import json

from django.contrib import admin as django_admin
from django.contrib.auth import get_user_model
from django.contrib.staticfiles import finders
from django.core.management import call_command
from django.test import RequestFactory, TestCase, override_settings
from django.urls import reverse

from .admin import FaunaPonzonosaGuideAdmin
from .models import DirectoryContact, FaunaPonzonosaGuide, Guide, Shelter


class SeededTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_content", verbosity=0)


class PageTests(SeededTestCase):
    def test_dashboard_renders_sos_and_content(self):
        response = self.client.get(reverse("core:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Mantén presionado 2 segundos")
        self.assertContains(response, "Picadura de alacrán")
        self.assertContains(response, "Módulos de acción rápida")

    def test_guide_list_renders_all_guides(self):
        response = self.client.get(reverse("core:guide_list"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["result_count"], Guide.objects.count())
        self.assertContains(response, "Guías de emergencia")

    def test_guide_list_server_search(self):
        response = self.client.get(reverse("core:guide_list"), {"q": "alacran"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual([guide.slug for guide in response.context["guides"]], ["picadura-de-alacran"])

    def test_guide_list_category_filter(self):
        response = self.client.get(reverse("core:guide_list"), {"categoria": "clima"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual([guide.slug for guide in response.context["guides"]], ["inundacion-repentina"])

    def test_guide_detail_with_checklist(self):
        response = self.client.get(reverse("core:guide_detail", args=["picadura-de-alacran"]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Lo que nunca debes hacer")
        self.assertContains(response, "Suero antialacrán")
        self.assertContains(response, "data-step-id=")
        self.assertContains(response, "Ventana crítica de reacción")

    def test_contingency_phases(self):
        response = self.client.get(reverse("core:guide_detail", args=["inundacion-repentina"]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["phases"]), 3)
        self.assertContains(response, "Nunca cruces corrientes de agua")

        phase_response = self.client.get(
            reverse("core:guide_detail", args=["inundacion-repentina"]), {"fase": "despues"}
        )
        self.assertEqual(phase_response.context["active_phase"].slug, "despues")

    def test_guide_without_symptoms_omits_alarm_block(self):
        response = self.client.get(reverse("core:guide_detail", args=["mochila-72h"]))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Señales de alarma")

    def test_unknown_guide_returns_404(self):
        response = self.client.get(reverse("core:guide_detail", args=["no-existe"]))
        self.assertEqual(response.status_code, 404)

    def test_directory_and_shelters(self):
        response = self.client.get(reverse("core:directory"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Directorio local")
        self.assertContains(response, "Centro de Salud Comunitario")
        self.assertContains(response, "tel:5550142")
        for shelter in Shelter.objects.all():
            self.assertContains(response, shelter.name)

    def test_offline_hub(self):
        response = self.client.get(reverse("core:offline"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Centro offline")
        self.assertContains(response, "Descargar contenido")
        self.assertContains(response, "service worker")

    def test_offline_fallback(self):
        response = self.client.get(reverse("core:offline_fallback"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Esta página no está guardada")

    def test_pages_do_not_load_external_assets(self):
        response = self.client.get(reverse("core:dashboard"))
        html = response.content.decode()
        for origin in ("fonts.googleapis.com", "cdn.tailwindcss.com", "unpkg.com", "cdn.jsdelivr.net"):
            self.assertNotIn(origin, html)


class ApiTests(SeededTestCase):
    def test_search_index_shape_and_count(self):
        response = self.client.get(reverse("core:search_index"))
        self.assertEqual(response.status_code, 200)
        payload = json.loads(response.content)
        self.assertEqual(payload["count"], Guide.objects.count())
        self.assertEqual(len(payload["guides"]), Guide.objects.count())
        first = payload["guides"][0]
        for key in ("title", "url", "category", "accent", "risk", "search"):
            self.assertIn(key, first)

    def test_offline_manifest_lists_every_page(self):
        response = self.client.get(reverse("core:offline_manifest"))
        self.assertEqual(response.status_code, 200)
        payload = json.loads(response.content)
        urls = payload["urls"]
        self.assertIn(reverse("core:dashboard"), urls)
        self.assertIn(reverse("core:directory"), urls)
        self.assertIn(reverse("core:offline_fallback"), urls)
        self.assertIn(reverse("core:search_index"), urls)
        for guide in Guide.objects.all():
            self.assertIn(guide.get_absolute_url(), urls)
        self.assertEqual(payload["count"], len(urls))

    def test_manifest_and_service_worker_are_served_from_root(self):
        manifest_response = self.client.get(reverse("core:web_manifest"))
        self.assertEqual(manifest_response.status_code, 200)
        self.assertIn("application/manifest+json", manifest_response["Content-Type"])
        manifest = json.loads(manifest_response.content)
        self.assertEqual(manifest["start_url"], "/")
        self.assertEqual(manifest["scope"], "/")
        sizes = {icon["sizes"] for icon in manifest["icons"]}
        self.assertIn("192x192", sizes)
        self.assertIn("512x512", sizes)

        sw_response = self.client.get(reverse("core:service_worker"))
        self.assertEqual(sw_response.status_code, 200)
        self.assertEqual(sw_response["Service-Worker-Allowed"], "/")
        self.assertIn("javascript", sw_response["Content-Type"])
        body = sw_response.content.decode()
        self.assertIn("kanan-shell-v1", body)
        self.assertIn("/sin-conexion/", body)


class StaticAssetTests(TestCase):
    def test_critical_assets_exist(self):
        for path in (
            "core/css/app.css",
            "core/js/config.js",
            "core/js/app.js",
            "core/js/sw.js",
            "core/manifest.webmanifest",
            "core/img/favicon.svg",
            "core/img/icon-192.png",
            "core/img/icon-512.png",
            "core/img/icon-maskable-512.png",
            "core/img/apple-touch-icon.png",
        ):
            self.assertIsNotNone(finders.find(path), f"Falta el estático {path}")

    def test_manifest_is_valid_json(self):
        from pathlib import Path

        from django.conf import settings

        data = json.loads((Path(settings.BASE_DIR) / "static/core/manifest.webmanifest").read_text())
        self.assertEqual(data["name"], "Kanán · Auxilio comunitario")
        self.assertEqual(data["display"], "standalone")


@override_settings(DEBUG=False)
class NotFoundTests(SeededTestCase):
    def test_custom_404(self):
        response = self.client.get("/esta-pagina-no-existe/")
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, "No encontramos esa página", status_code=404)


class AdminTests(SeededTestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.user = get_user_model().objects.create_superuser(
            username="admin", email="admin@example.com", password="clave-de-prueba-2026"
        )

    def setUp(self):
        self.client.force_login(self.user)

    def test_admin_index_lists_sections_per_category(self):
        response = self.client.get(reverse("admin:index"))
        self.assertEqual(response.status_code, 200)
        for name in (
            "Fauna ponzoñosa",
            "Clima y desastres",
            "Primeros auxilios",
            "Preparación",
            "Todas las guías",
        ):
            self.assertContains(response, name)

    def test_category_sections_only_list_their_guides(self):
        sections = [
            ("core_faunaponzonosaguide_changelist", "fauna"),
            ("core_climadesastresguide_changelist", "clima"),
            ("core_primerosauxiliosguide_changelist", "primeros-auxilios"),
            ("core_preparacionguide_changelist", "preparacion"),
        ]
        for url_name, slug in sections:
            response = self.client.get(reverse(f"admin:{url_name}"))
            self.assertEqual(response.status_code, 200)
            guides = list(response.context["cl"].result_list)
            self.assertTrue(guides, f"{slug} no mostró guías")
            self.assertTrue(all(guide.category.slug == slug for guide in guides))

    def test_category_section_filters_by_risk(self):
        response = self.client.get(
            reverse("admin:core_faunaponzonosaguide_changelist"), {"risk": "critical"}
        )
        self.assertEqual(response.status_code, 200)
        guides = list(response.context["cl"].result_list)
        self.assertTrue(guides)
        self.assertTrue(all(guide.risk == "critical" for guide in guides))

    def test_add_form_hides_category_field(self):
        response = self.client.get(reverse("admin:core_faunaponzonosaguide_add"))
        self.assertEqual(response.status_code, 200)
        form = response.context["adminform"].form
        self.assertNotIn("category", form.fields)
        self.assertIn("title", form.fields)
        self.assertIn("summary", form.fields)

    def test_saving_from_category_section_assigns_category(self):
        model_admin = FaunaPonzonosaGuideAdmin(FaunaPonzonosaGuide, django_admin.site)
        request = RequestFactory().get("/admin/core/faunaponzonosaguide/add/")
        request.user = self.user
        guide = FaunaPonzonosaGuide(
            title="Picadura de araña",
            slug="picadura-de-arana",
            summary="Lava la zona y vigila signos de alarma.",
            kind="first_aid",
            risk="high",
            icon="bug",
        )
        model_admin.save_model(request, guide, form=None, change=False)
        guide.refresh_from_db()
        self.assertEqual(guide.category.slug, "fauna")

    def test_all_guides_section_still_lists_everything(self):
        response = self.client.get(reverse("admin:core_guide_changelist"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["cl"].result_list), Guide.objects.count())

    def test_guide_change_form_shows_preview_link(self):
        guide = Guide.objects.get(slug="picadura-de-alacran")
        response = self.client.get(reverse("admin:core_guide_change", args=[guide.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, guide.get_absolute_url())
        self.assertContains(response, "Abrir en la app")

    def test_icon_field_is_a_select(self):
        response = self.client.get(reverse("admin:core_faunaponzonosaguide_add"))
        form = response.context["adminform"].form
        self.assertEqual(form.fields["icon"].widget.__class__.__name__, "Select")
        values = [value for value, label in form.fields["icon"].widget.choices]
        self.assertIn("bug", values)
        self.assertIn("medical-cross", values)

    def test_every_icon_has_a_spanish_label(self):
        response = self.client.get(reverse("admin:core_faunaponzonosaguide_add"))
        choices = response.context["adminform"].form.fields["icon"].widget.choices
        untranslated = [value for value, label in choices if value and label == value]
        self.assertEqual(untranslated, [])

    def test_creating_a_guide_from_its_category_section(self):
        data = {
            "title": "Picadura de araña violinista",
            "slug": "picadura-de-arana-violinista",
            "subtitle": "Loxosceles",
            "kind": "first_aid",
            "risk": "high",
            "icon": "bug",
            "summary": "Lava la zona y busca valoración médica.",
            "keywords": "araña, violinista, picadura",
            "order": "0",
            "critical_note": "",
            "call_label": "",
            "call_number": "",
            "antidote_title": "",
            "antidote_note": "",
            "antidote_stock": "",
            "antidote_contact": "",
        }
        for prefix in ("phases", "steps", "warnings", "symptoms"):
            data[f"{prefix}-TOTAL_FORMS"] = "0"
            data[f"{prefix}-INITIAL_FORMS"] = "0"
            data[f"{prefix}-MIN_NUM_FORMS"] = "0"
            data[f"{prefix}-MAX_NUM_FORMS"] = "1000"

        response = self.client.post(reverse("admin:core_faunaponzonosaguide_add"), data)
        if response.status_code != 302:
            form = response.context["adminform"].form
            inline_errors = [f.errors for f in response.context["inline_admin_formsets"]]
            self.fail(f"No se guardó: {form.errors} / inlines: {inline_errors}")

        guide = Guide.objects.get(slug="picadura-de-arana-violinista")
        self.assertEqual(guide.category.slug, "fauna")
        self.assertEqual(guide.risk, "high")

