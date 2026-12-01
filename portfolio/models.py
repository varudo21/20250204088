from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Profile(models.Model):
    full_name = models.CharField("Naran kompletu", max_length=150)
    title = models.CharField("Profisaun / títulu", max_length=150)
    short_intro = models.CharField("Introdusaun badak", max_length=300)
    biography = models.TextField("Biografia")
    photo = models.ImageField("Fotografia perfil", upload_to="perfil/", blank=True, null=True)
    birth_date = models.DateField("Data moris", blank=True, null=True)
    birth_place = models.CharField("Fatin moris", max_length=120, blank=True)
    email = models.EmailField("Email")
    phone = models.CharField("Nú. telefone", max_length=30)
    address = models.CharField("Hela fatin", max_length=200)
    roles = models.CharField(
        "Profisaun (efeitu hakerek)", max_length=200, blank=True,
        help_text="Hamutuk ho vírgula. Ezemplu: Web Developer, Tech Enthusiast",
    )
    available = models.BooleanField("Disponível ba servisu / kolaborasaun", default=True)
    cv_file = models.FileField("Ficheiru CV (PDF)", upload_to="cv/", blank=True, null=True)
    whatsapp = models.CharField("Nú. WhatsApp", max_length=30, blank=True, help_text="Ezemplu: 67077000000 (la iha +)")
    github_url = models.URLField("Link GitHub", blank=True)
    linkedin_url = models.URLField("Link LinkedIn", blank=True)
    facebook_url = models.URLField("Link Facebook", blank=True)
    instagram_url = models.URLField("Link Instagram", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Perfil"
        verbose_name_plural = "Perfil"
        ordering = ["id"]

    def __str__(self):
        return self.full_name

    @property
    def initials(self):
        parts = [w for w in self.full_name.split() if w]
        return "".join(w[0] for w in parts[:2]).upper() or "PP"

    @property
    def role_list(self):
        roles = [r.strip() for r in self.roles.split(",") if r.strip()]
        return roles or [self.title]

    @property
    def whatsapp_link(self):
        digits = "".join(c for c in self.whatsapp if c.isdigit())
        return f"https://wa.me/{digits}" if digits else ""


class Education(models.Model):
    institution = models.CharField("Naran instituisaun", max_length=150)
    level = models.CharField("Nivel edukasaun", max_length=80)
    field_of_study = models.CharField("Departamentu / área estudu", max_length=150)
    start_year = models.PositiveSmallIntegerField(
        "Tinan hahú", validators=[MinValueValidator(1950), MaxValueValidator(2100)]
    )
    end_year = models.PositiveSmallIntegerField(
        "Tinan remata", blank=True, null=True,
        validators=[MinValueValidator(1950), MaxValueValidator(2100)],
    )
    description = models.TextField("Deskrisaun", blank=True)

    class Meta:
        verbose_name = "Edukasaun"
        verbose_name_plural = "Edukasaun"
        ordering = ["-start_year", "-id"]

    def __str__(self):
        return f"{self.level} - {self.institution}"


class Skill(models.Model):
    CATEGORIES = [
        ("programasaun", "Programasaun"),
        ("web", "Web & Frontend"),
        ("database", "Database"),
        ("ferramenta", "Ferramenta"),
        ("seluk", "Seluk"),
    ]
    name = models.CharField("Naran abilidade", max_length=80)
    category = models.CharField("Kategoria", max_length=20, choices=CATEGORIES, default="web")
    icon = models.CharField(
        "Íkonu (Bootstrap Icons)", max_length=60, default="bi-code-slash",
        help_text="Ezemplu: bi-code-slash, bi-database, bi-filetype-py",
    )
    level = models.PositiveSmallIntegerField(
        "Nivel (0 to 100)", default=50,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    order = models.PositiveSmallIntegerField("Orden", default=0)

    class Meta:
        verbose_name = "Abilidade"
        verbose_name_plural = "Abilidade"
        ordering = ["order", "name"]

    def __str__(self):
        return self.name


class Project(models.Model):
    name = models.CharField("Naran projetu", max_length=150)
    description = models.TextField("Deskrisaun projetu")
    image = models.ImageField("Fotografia projetu", upload_to="projetu/", blank=True, null=True)
    technologies = models.CharField(
        "Teknolojia ne'ebé uza", max_length=200, help_text="Hamutuk ho vírgula: Python, Django, MySQL"
    )
    github_url = models.URLField("Link GitHub", blank=True)
    website_url = models.URLField("Link website projetu", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Projetu"
        verbose_name_plural = "Projetu"
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    @property
    def tech_list(self):
        return [t.strip() for t in self.technologies.split(",") if t.strip()]


class Experience(models.Model):
    institution = models.CharField("Instituisaun / empresa", max_length=150)
    position = models.CharField("Kargu servisu", max_length=120)
    start_date = models.DateField("Data hahú")
    end_date = models.DateField("Data remata", blank=True, null=True)
    description = models.TextField("Deskrisaun esperiénsia", blank=True)

    class Meta:
        verbose_name = "Esperiénsia"
        verbose_name_plural = "Esperiénsia"
        ordering = ["-start_date", "-id"]

    def __str__(self):
        return f"{self.position} - {self.institution}"


class ContactMessage(models.Model):
    visitor_name = models.CharField("Naran visitante", max_length=120)
    visitor_email = models.EmailField("Email visitante")
    subject = models.CharField("Assuntu", max_length=150)
    message = models.TextField("Mensajen")
    is_read = models.BooleanField("Ona lee", default=False)
    sent_at = models.DateTimeField("Data haruka", auto_now_add=True)

    class Meta:
        verbose_name = "Mensajen"
        verbose_name_plural = "Mensajen"
        ordering = ["-sent_at"]

    def __str__(self):
        return f"{self.visitor_name}: {self.subject}"


class Service(models.Model):
    icon = models.CharField(
        "Íkonu (Bootstrap Icons)", max_length=60, default="bi-code-slash",
        help_text="Ezemplu: bi-globe2, bi-database, bi-phone",
    )
    title = models.CharField("Naran servisu", max_length=100)
    description = models.TextField("Deskrisaun servisu")
    order = models.PositiveSmallIntegerField("Orden", default=0)

    class Meta:
        verbose_name = "Servisu"
        verbose_name_plural = "Servisu"
        ordering = ["order", "id"]

    def __str__(self):
        return self.title


class Certificate(models.Model):
    title = models.CharField("Naran sertifikadu", max_length=150)
    issuer = models.CharField("Instituisaun ne'ebé fó", max_length=150)
    year = models.PositiveSmallIntegerField(
        "Tinan", validators=[MinValueValidator(1950), MaxValueValidator(2100)]
    )
    image = models.ImageField("Fotografia sertifikadu", upload_to="sertifikadu/", blank=True, null=True)
    url = models.URLField("Link verifikasaun", blank=True)

    class Meta:
        verbose_name = "Sertifikadu"
        verbose_name_plural = "Sertifikadu"
        ordering = ["-year", "-id"]

    def __str__(self):
        return f"{self.title} ({self.issuer})"
