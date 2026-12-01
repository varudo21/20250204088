"""Hatama dadus ezemplu ba teste: python manage.py seed_data  (--reset atu troka dadus antigu)"""
from datetime import date

from django.core.management.base import BaseCommand

from portfolio.models import (Certificate, ContactMessage, Education, Experience,
                              Profile, Project, Service, Skill)


class Command(BaseCommand):
    help = "Hatama dadus ezemplu (perfil, servisu, abilidade, projetu, edukasaun, esperiénsia, sertifikadu, mensajen)."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Hamoos dadus antigu uluk.")

    def handle(self, *args, **options):
        if options["reset"]:
            for m in (Profile, Education, Skill, Project, Experience, Service, Certificate, ContactMessage):
                m.objects.all().delete()
        elif Profile.objects.exists():
            self.stdout.write(self.style.WARNING("Dadus iha ona. Uza --reset atu troka."))
            return

        Profile.objects.create(
            full_name="Naran Kompletu",
            photo="perfil/profile.jpg",  # media/perfil/profile.jpg (ita nia foto)
            title="Programadór Web Python Django",
            roles="Programadór Web Python Django, Estudante Informátika, Tech Enthusiast",
            short_intro="Ha'u dezenvolve website no sistema moderna ho Python, Django no MySQL ba negósiu no instituisaun.",
            biography=("Ha'u estudante informátika ne'ebé gosta konstrui aplikasaun web ne'ebé simples, seguru no útil.\n\n"
                       "Ha'u iha esperiénsia ho Python, Django, MySQL no dezeñu website responsivu. "
                       "Ha'u hakarak kontinua aprende no servisu iha projetu ne'ebé fó benefísiu ba komunidade."),
            birth_date=date(2002, 1, 15), birth_place="Dili", available=True,
            email="naran@email.com", phone="+670 7700 0000", whatsapp="67077000000",
            address="Dili, Timor-Leste",
            github_url="https://github.com/", linkedin_url="https://www.linkedin.com/",
            facebook_url="https://www.facebook.com/", instagram_url="https://www.instagram.com/",
        )
        Service.objects.bulk_create([
            Service(icon="bi-globe2", title="Dezeñu Website", order=1,
                    description="Halo website responsivu no moderna ba negósiu, eskola no organizasaun."),
            Service(icon="bi-boxes", title="Sistema Web Django", order=2,
                    description="Harii sistema jestaun dadus ho login, CRUD, relatóriu no painel administradór."),
            Service(icon="bi-database", title="Database & SQL", order=3,
                    description="Dezeña ERD, normalizasaun no database MySQL ne'ebé organizadu no seguru."),
            Service(icon="bi-file-earmark-spreadsheet", title="Relatóriu Excel", order=4,
                    description="Halo sistema relatóriu finanseiru no dadus iha Excel ho menu no formula automátiku."),
        ])
        Skill.objects.bulk_create([
            Skill(name="Python", category="programasaun", icon="bi-filetype-py", level=85, order=1),
            Skill(name="PHP", category="programasaun", icon="bi-filetype-php", level=65, order=2),
            Skill(name="JavaScript", category="programasaun", icon="bi-filetype-js", level=70, order=3),
            Skill(name="Django", category="web", icon="bi-boxes", level=80, order=4),
            Skill(name="HTML", category="web", icon="bi-filetype-html", level=90, order=5),
            Skill(name="CSS", category="web", icon="bi-filetype-css", level=85, order=6),
            Skill(name="Bootstrap", category="web", icon="bi-bootstrap", level=88, order=7),
            Skill(name="MySQL", category="database", icon="bi-database", level=80, order=8),
            Skill(name="SQL", category="database", icon="bi-table", level=82, order=9),
            Skill(name="Git & GitHub", category="ferramenta", icon="bi-github", level=70, order=10),
            Skill(name="Excel", category="ferramenta", icon="bi-file-earmark-excel", level=85, order=11),
            Skill(name="VS Code", category="ferramenta", icon="bi-code-square", level=90, order=12),
        ])
        Project.objects.bulk_create([
            Project(name="Sistema Jestaun Estudante", technologies="Python, Django, MySQL, Bootstrap",
                    description="Sistema ba jere dadus estudante, departamentu no nota ho login administradór.",
                    github_url="https://github.com/"),
            Project(name="CRUD Estudante PHP", technologies="PHP, MySQL, Bootstrap",
                    description="Aplikasaun CRUD ho dashboard, paginasaun, pesquiza no seguransa CSRF.",
                    github_url="https://github.com/"),
            Project(name="Website Eskola", technologies="HTML, CSS, JavaScript, PHP",
                    description="Website informasaun eskola ho notísia, galeria no formuláriu kontaktu."),
            Project(name="Sistema Finansas Família", technologies="Excel, Python",
                    description="Ferramenta ba kontrola despeza no reseita família ho relatóriu fulan-fulan."),
        ])
        Education.objects.bulk_create([
            Education(institution="Universidade Nacional Timor Lorosa'e (UNTL)", level="Lisensiatura",
                      field_of_study="Enjeñaria Informátika", start_year=2022,
                      description="Estudu programasaun, database, rede no dezenvolvimentu web."),
            Education(institution="Eskola Sekundária Jerál", level="Sekundária", field_of_study="Siénsia Naturál",
                      start_year=2019, end_year=2022, description="Hetan baze matemátika no siénsia."),
        ])
        Experience.objects.bulk_create([
            Experience(institution="Laboratóriu Informátika", position="Asisténte Laboratóriu",
                       start_date=date(2024, 3, 1), end_date=None,
                       description="Ajuda estudante iha prátika programasaun no mantein komputadór laboratóriu."),
            Experience(institution="Projetu Komunidade", position="Dezeñadór Website Voluntáriu",
                       start_date=date(2023, 6, 1), end_date=date(2024, 2, 1),
                       description="Halo website simples ba organizasaun komunidade lokál."),
        ])
        Certificate.objects.bulk_create([
            Certificate(title="Python & Django Dezenvolvimentu Web", issuer="Kursu Online", year=2025),
            Certificate(title="Database MySQL Báziku", issuer="Sentru Formasaun Informátika", year=2024),
            Certificate(title="Dezeñu Web HTML & CSS", issuer="Sentru Formasaun Informátika", year=2023),
        ])
        ContactMessage.objects.bulk_create([
            ContactMessage(visitor_name="Maria Soares", visitor_email="maria@email.com",
                           subject="Proposta projetu website", message="Bondia. Ami hakarak halo website ba ami nia empreza. Bele ko'alia?"),
            ContactMessage(visitor_name="João Pereira", visitor_email="joao@email.com",
                           subject="Pergunta kona-ba kursu", message="Obrigadu ba portofóliu di'ak. Ita-boot fó kursu Django ka lae?", is_read=True),
        ])
        self.stdout.write(self.style.SUCCESS("Dadus ezemplu hatama ona. Kria admin ho: python manage.py createsuperuser"))
