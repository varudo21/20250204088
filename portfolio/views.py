import math
from collections import Counter

from django.contrib import messages
from django.shortcuts import redirect
from django.views.generic import FormView, TemplateView

from .forms import ContactForm
from .models import Certificate, Education, Experience, Project, Service, Skill


class HomeView(TemplateView):
    template_name = "portfolio/home.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["skills"] = Skill.objects.all()[:6]
        ctx["skills_count"] = Skill.objects.count()
        ctx["projects"] = Project.objects.all()[:3]
        ctx["projects_count"] = Project.objects.count()
        ctx["services"] = Service.objects.all()[:6]
        ctx["educations"] = Education.objects.all()[:2]
        ctx["experiences"] = Experience.objects.all()[:2]
        ctx["certificates"] = Certificate.objects.all()[:3]
        ctx["certificates_count"] = Certificate.objects.count()
        ctx["experience_count"] = Experience.objects.count()
        ctx["stat_cards"] = [
            ("Projetu", ctx["projects_count"], "bi-kanban-fill", "c-blue"),
            ("Abilidade", ctx["skills_count"], "bi-lightning-charge-fill", "c-indigo"),
            ("Sertifikadu", ctx["certificates_count"], "bi-award-fill", "c-pink"),
            ("Esperiénsia", ctx["experience_count"], "bi-briefcase-fill", "c-green"),
        ]
        return ctx


class AboutView(TemplateView):
    template_name = "portfolio/about.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["services"] = Service.objects.all()
        return ctx


class EducationView(TemplateView):
    template_name = "portfolio/education.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["educations"] = Education.objects.all()
        return ctx


class SkillsView(TemplateView):
    template_name = "portfolio/skills.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        skills = list(Skill.objects.all())
        groups = []
        for key, label in Skill.CATEGORIES:
            items = [s for s in skills if s.category == key]
            if items:
                groups.append({
                    "key": key, "label": label, "skills": items,
                    "avg": round(sum(i.level for i in items) / len(items)),
                })
        ctx["groups"] = groups
        ctx["skills_count"] = len(skills)
        avg = round(sum(s.level for s in skills) / len(skills)) if skills else 0
        circ = 2 * math.pi * 52
        ctx["average"] = avg
        ctx["donut_c"] = round(circ, 2)
        ctx["donut_len"] = round(circ * avg / 100, 2)
        return ctx


class ProjectsView(TemplateView):
    template_name = "portfolio/projects.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        projects = list(Project.objects.all())
        counter = Counter(t for p in projects for t in p.tech_list)
        ctx["projects"] = projects
        ctx["techs"] = [t for t, _ in counter.most_common(8)]
        return ctx


class ExperienceView(TemplateView):
    template_name = "portfolio/experience.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["experiences"] = Experience.objects.all()
        return ctx


class CertificateView(TemplateView):
    template_name = "portfolio/certificates.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["certificates"] = Certificate.objects.all()
        return ctx


class ContactView(FormView):
    template_name = "portfolio/contact.html"
    form_class = ContactForm

    def form_valid(self, form):
        form.save()
        messages.success(self.request, "Mensajen haruka ho susesu. Obrigadu! Ha'u sei hatán lalais.")
        return redirect("kontaktu")

    def form_invalid(self, form):
        messages.error(self.request, "Mensajen la haruka. Favór korrije kampu sira ne'ebé marka.")
        return super().form_invalid(form)
