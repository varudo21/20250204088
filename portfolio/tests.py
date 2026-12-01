import tempfile

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import (Certificate, ContactMessage, Education, Experience, Profile,
                     Project, Service, Skill)


class PublicPagesTests(TestCase):
    def test_all_public_pages_open_even_when_empty(self):
        for name in ["inisiu", "kona_ba_hau", "edukasaun", "abilidade", "projetu", "esperiensia", "sertifikadu", "kontaktu"]:
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)

    def test_pages_show_data(self):
        Profile.objects.create(full_name="Ana Silva", title="Dev", short_intro="Hi", biography="Bio",
                               email="a@a.com", phone="1", address="Dili")
        Skill.objects.create(name="Python", level=80)
        Project.objects.create(name="Proj X", description="d", technologies="Python, Django")
        Education.objects.create(institution="UNTL", level="S1", field_of_study="TI", start_year=2020)
        Experience.objects.create(institution="Lab", position="Asisten", start_date="2024-01-01")
        self.assertContains(self.client.get(reverse("inisiu")), "Ana Silva")
        self.assertContains(self.client.get(reverse("projetu")), "Proj X")
        self.assertContains(self.client.get(reverse("edukasaun")), "UNTL")
        self.assertContains(self.client.get(reverse("esperiensia")), "Asisten")
        self.assertContains(self.client.get(reverse("abilidade")), "Python")


class ContactFormTests(TestCase):
    data = {"visitor_name": "Ema", "visitor_email": "ema@x.com", "subject": "Hi", "message": "Mensajen ba teste ne'e."}

    def test_contact_saved(self):
        r = self.client.post(reverse("kontaktu"), self.data)
        self.assertRedirects(r, reverse("kontaktu"))
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_invalid_shows_tetum_error(self):
        r = self.client.post(reverse("kontaktu"), {**self.data, "visitor_email": "salah", "subject": ""})
        self.assertEqual(ContactMessage.objects.count(), 0)
        self.assertContains(r, "Kampu ne&#x27;e tenki prense.")
        self.assertContains(r, "Valór ne&#x27;ebé hatama la válidu.")

    def test_honeypot_blocks_bot(self):
        self.client.post(reverse("kontaktu"), {**self.data, "website": "http://spam"})
        self.assertEqual(ContactMessage.objects.count(), 0)


class DashboardTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("admin", password="Tes-Pass-123")

    def test_anonymous_redirected_everywhere(self):
        urls = [reverse("painel_index"), reverse("painel_perfil"), reverse("painel_perfil_foun"),
                reverse("painel_mensajen"), reverse("painel_projetu_foun")]
        for u in urls:
            r = self.client.get(u)
            self.assertEqual(r.status_code, 302, u)
            self.assertIn("/painel/login/", r["Location"])

    def test_login_wrong_password_tetum(self):
        r = self.client.post(reverse("painel_login"), {"username": "admin", "password": "salah"})
        self.assertContains(r, "la loos")

    def test_login_logout(self):
        r = self.client.post(reverse("painel_login"), {"username": "admin", "password": "Tes-Pass-123"})
        self.assertRedirects(r, reverse("painel_index"))
        self.assertEqual(self.client.get(reverse("painel_index")).status_code, 200)
        self.client.post(reverse("painel_logout"))
        self.assertEqual(self.client.get(reverse("painel_index")).status_code, 302)

    def test_crud_skill(self):
        self.client.force_login(self.user)
        r = self.client.post(reverse("painel_abilidade_foun"), {"name": "Go", "category": "programasaun", "icon": "bi-code", "level": 70, "order": 1})
        self.assertRedirects(r, reverse("painel_abilidade"))
        s = Skill.objects.get(name="Go")
        self.assertContains(self.client.get(reverse("painel_abilidade")), "Go")
        self.client.post(reverse("painel_abilidade_hadia", args=[s.pk]), {"name": "Golang", "category": "programasaun", "icon": "bi-code", "level": 75, "order": 1})
        s.refresh_from_db()
        self.assertEqual(s.name, "Golang")
        self.assertEqual(self.client.get(reverse("painel_abilidade_hamoos", args=[s.pk])).status_code, 200)
        self.client.post(reverse("painel_abilidade_hamoos", args=[s.pk]))
        self.assertFalse(Skill.objects.exists())

    def test_skill_level_validation(self):
        self.client.force_login(self.user)
        r = self.client.post(reverse("painel_abilidade_foun"), {"name": "X", "category": "web", "icon": "code", "level": 150, "order": 1})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Valór tenki ki&#x27;ik ka hanesan 100")
        self.assertContains(r, "Íkonu tenki hahú")

    def test_all_list_and_form_pages_render(self):
        self.client.force_login(self.user)
        for key in ["perfil", "edukasaun", "abilidade", "projetu", "esperiensia"]:
            self.assertEqual(self.client.get(reverse(f"painel_{key}")).status_code, 200, key)
            self.assertEqual(self.client.get(reverse(f"painel_{key}_foun")).status_code, 200, key)

    def test_project_upload_photo(self):
        gif = (b"GIF87a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff,\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;")
        with tempfile.TemporaryDirectory() as tmp, override_settings(MEDIA_ROOT=tmp):
            self.client.force_login(self.user)
            img = SimpleUploadedFile("foto.png", gif, content_type="image/png")
            from PIL import Image
            import io
            buf = io.BytesIO(); Image.new("RGB", (4, 4), "blue").save(buf, "PNG")
            img = SimpleUploadedFile("foto.png", buf.getvalue(), content_type="image/png")
            r = self.client.post(reverse("painel_projetu_foun"),
                                 {"name": "P", "description": "d", "technologies": "Python", "image": img})
            self.assertRedirects(r, reverse("painel_projetu"))
            self.assertTrue(Project.objects.get().image.name.startswith("projetu/"))

    def test_upload_rejects_non_image(self):
        with tempfile.TemporaryDirectory() as tmp, override_settings(MEDIA_ROOT=tmp):
            self.client.force_login(self.user)
            bad = SimpleUploadedFile("x.txt", b"hello", content_type="text/plain")
            r = self.client.post(reverse("painel_projetu_foun"),
                                 {"name": "P", "description": "d", "technologies": "Python", "image": bad})
            self.assertEqual(r.status_code, 200)
            self.assertFalse(Project.objects.exists())

    def test_messages_flow(self):
        self.client.force_login(self.user)
        m = ContactMessage.objects.create(visitor_name="A", visitor_email="a@a.com", subject="S", message="Mensajen naruk ida")
        self.assertContains(self.client.get(reverse("painel_index")), "Total Mensajen")
        self.assertContains(self.client.get(reverse("painel_mensajen_detallu", args=[m.pk])), "Marka nu'udar lee")
        self.assertFalse(ContactMessage.objects.get().is_read)
        self.client.post(reverse("painel_mensajen_lee", args=[m.pk]))
        self.assertTrue(ContactMessage.objects.get().is_read)
        self.assertEqual(self.client.get(reverse("painel_mensajen") + "?filtru=foun").status_code, 200)
        self.client.post(reverse("painel_mensajen_hamoos", args=[m.pk]))
        self.assertFalse(ContactMessage.objects.exists())

    def test_logout_requires_post(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("painel_logout")).status_code, 405)


class NewSectionsTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("admin", password="Tes-Pass-123")

    def test_service_and_certificate_show_on_site(self):
        Service.objects.create(icon="bi-globe2", title="Dezeñu Website X", description="d")
        Certificate.objects.create(title="Sertifikadu Y", issuer="Sentru", year=2025)
        self.assertContains(self.client.get(reverse("inisiu")), "Dezeñu Website X")
        self.assertContains(self.client.get(reverse("sertifikadu")), "Sertifikadu Y")

    def test_profile_helpers(self):
        p = Profile(full_name="Ana Maria Silva", title="Dev", roles="A, B", whatsapp="+670 7700-0000")
        self.assertEqual(p.initials, "AM")
        self.assertEqual(p.role_list, ["A", "B"])
        self.assertEqual(p.whatsapp_link, "https://wa.me/67077000000")

    def test_dashboard_crud_service_and_certificate(self):
        self.client.force_login(self.user)
        r = self.client.post(reverse("painel_servisu_foun"), {"icon": "bi-globe2", "title": "Web", "description": "x", "order": 1})
        self.assertRedirects(r, reverse("painel_servisu"))
        r = self.client.post(reverse("painel_sertifikadu_foun"), {"title": "Kursu", "issuer": "UNTL", "year": 2025})
        self.assertRedirects(r, reverse("painel_sertifikadu"))
        self.assertEqual(Service.objects.count(), 1)
        self.assertEqual(Certificate.objects.count(), 1)
        self.assertEqual(self.client.get(reverse("painel_index")).status_code, 200)

    def test_skills_page_groups_and_average(self):
        Skill.objects.create(name="Python", category="programasaun", level=80)
        Skill.objects.create(name="MySQL", category="database", level=60)
        r = self.client.get(reverse("abilidade"))
        self.assertContains(r, "Programasaun")
        self.assertContains(r, "70%")
