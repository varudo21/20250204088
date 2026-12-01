"""Views painel administrasaun (hotu proteje ho login)."""
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.db.models.fields.files import FieldFile
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import (CreateView, DeleteView, DetailView, ListView,
                                  TemplateView, UpdateView)

from .forms import (CertificateForm, EducationForm, ExperienceForm, LoginForm,
                    ProfileForm, ProjectForm, ServiceForm, SkillForm)
from .models import (Certificate, ContactMessage, Education, Experience,
                     Profile, Project, Service, Skill)


class Cfg:
    """Konfigurasaun ba CRUD ida-idak."""

    def __init__(self, key, model, form, title, singular, icon, columns):
        self.key, self.model, self.form = key, model, form
        self.title, self.singular, self.icon, self.columns = title, singular, icon, columns
        self.url_list = f"painel_{key}"
        self.url_add = f"painel_{key}_foun"
        self.url_edit = f"painel_{key}_hadia"
        self.url_delete = f"painel_{key}_hamoos"


CONFIGS = {
    "perfil": Cfg("perfil", Profile, ProfileForm, "Perfil", "perfil", "bi-person-badge",
                  [("Foto", "photo"), ("Naran", "full_name"), ("Profisaun", "title"), ("Email", "email")]),
    "edukasaun": Cfg("edukasaun", Education, EducationForm, "Edukasaun", "edukasaun", "bi-mortarboard",
                     [("Instituisaun", "institution"), ("Nivel", "level"), ("Área estudu", "field_of_study"),
                      ("Hahú", "start_year"), ("Remata", "end_year")]),
    "servisu": Cfg("servisu", Service, ServiceForm, "Servisu", "servisu", "bi-grid-1x2",
                   [("Íkonu", "icon"), ("Naran", "title"), ("Orden", "order")]),
    "abilidade": Cfg("abilidade", Skill, SkillForm, "Abilidade", "abilidade", "bi-lightning-charge",
                     [("Naran", "name"), ("Kategoria", "category"), ("Nivel (%)", "level"), ("Orden", "order")]),
    "projetu": Cfg("projetu", Project, ProjectForm, "Projetu", "projetu", "bi-kanban",
                   [("Foto", "image"), ("Naran", "name"), ("Teknolojia", "technologies"), ("Data", "created_at")]),
    "sertifikadu": Cfg("sertifikadu", Certificate, CertificateForm, "Sertifikadu", "sertifikadu", "bi-award",
                       [("Foto", "image"), ("Naran", "title"), ("Instituisaun", "issuer"), ("Tinan", "year")]),
    "esperiensia": Cfg("esperiensia", Experience, ExperienceForm, "Esperiénsia", "esperiénsia", "bi-briefcase",
                       [("Instituisaun", "institution"), ("Kargu", "position"),
                        ("Hahú", "start_date"), ("Remata", "end_date")]),
}
MESSAGE_CFG = Cfg("mensajen", ContactMessage, None, "Mensajen", "mensajen", "bi-envelope", [])


# ---------- Login / Logout ----------
class PainelLoginView(LoginView):
    template_name = "portfolio/dashboard/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True


class PainelLogoutView(LogoutView):
    http_method_names = ["post", "options"]

    def post(self, request, *args, **kwargs):
        messages.success(request, "Ita sai ona husi painel. Too bain!")
        return super().post(request, *args, **kwargs)


# ---------- Painel prinsipál ----------
class DashboardIndexView(LoginRequiredMixin, TemplateView):
    template_name = "portfolio/dashboard/index.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        stats = [(CONFIGS[k].title, CONFIGS[k].model.objects.count(), CONFIGS[k].icon, CONFIGS[k].url_list)
                 for k in CONFIGS]
        stats.append(("Mensajen", ContactMessage.objects.count(), "bi-envelope", "painel_mensajen"))
        labels = {"Perfil": "Total Perfil", "Edukasaun": "Total Edukasaun", "Abilidade": "Total Abilidade",
                  "Projetu": "Total Projetu", "Esperiénsia": "Total Esperiénsia", "Mensajen": "Total Mensajen",
                  "Servisu": "Total Servisu", "Sertifikadu": "Total Sertifikadu"}
        ctx["stats"] = [(labels[t], n, i, u) for t, n, i, u in stats]
        ctx["latest_messages"] = ContactMessage.objects.all()[:5]
        ctx["page_title"] = "Painel Prinsipál"
        ctx["profile"] = Profile.objects.first()
        ctx["top_skills"] = Skill.objects.order_by("-level", "name")[:6]
        ctx["latest_projects"] = Project.objects.all()[:4]
        ctx["skills_total"] = Skill.objects.count()
        ctx["unread_total"] = ContactMessage.objects.filter(is_read=False).count()
        ctx["week_bars"] = self._week_bars()
        ctx["donut_css"], ctx["donut_legend"] = self._skill_donut()
        return ctx

    @staticmethod
    def _week_bars():
        """Mensajen iha loron 7 ikus (bucket iha Python atu la presiza tabela timezone MySQL)."""
        today = timezone.localdate()
        days = [today - timedelta(days=i) for i in range(6, -1, -1)]
        counts = {d: 0 for d in days}
        since = timezone.now() - timedelta(days=8)
        for dt in ContactMessage.objects.filter(sent_at__gte=since).values_list("sent_at", flat=True):
            d = timezone.localtime(dt).date()
            if d in counts:
                counts[d] += 1
        peak = max(counts.values()) or 1
        return [{"label": d.strftime("%d/%m"), "count": c, "pct": max(6, round(c * 100 / peak)) if c else 4}
                for d, c in counts.items()]

    @staticmethod
    def _skill_donut():
        palette = ["#405189", "#0ab39c", "#299cdb", "#f7b84b", "#f06548"]
        rows = [(label, Skill.objects.filter(category=key).count()) for key, label in Skill.CATEGORIES]
        rows = [(l, n) for l, n in rows if n]
        total = sum(n for _, n in rows)
        if not total:
            return "conic-gradient(#e9ebf3 0 100%)", []
        stops, legend, acc = [], [], 0.0
        for i, (label, n) in enumerate(rows):
            color, share = palette[i % len(palette)], n * 100 / total
            stops.append(f"{color} {acc:.2f}% {acc + share:.2f}%")
            legend.append({"label": label, "count": n, "color": color})
            acc += share
        return "conic-gradient(" + ", ".join(stops) + ")", legend


# ---------- CRUD jenériku ----------
class CfgMixin(LoginRequiredMixin):
    cfg = None

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["cfg"] = self.cfg
        return ctx

    def get_success_url(self):
        return reverse(self.cfg.url_list)


def _cell(obj, attr):
    value = getattr(obj, attr, None)
    display = getattr(obj, f"get_{attr}_display", None)
    if display:
        return ("text", display())
    if isinstance(value, FieldFile):
        return ("img", value.url) if value else ("text", "-")
    if value in (None, ""):
        return ("text", "-")
    return ("text", value)


def make_crud(cfg):
    class ListV(CfgMixin, ListView):
        template_name = "portfolio/dashboard/list.html"
        model = cfg.model
        paginate_by = 10

        def get_context_data(self, **kwargs):
            ctx = super().get_context_data(**kwargs)
            ctx["page_title"] = f"Jestaun {cfg.title}"
            ctx["rows"] = [(o, [_cell(o, a) for _, a in cfg.columns]) for o in ctx["object_list"]]
            ctx["headers"] = [h for h, _ in cfg.columns]
            # Perfil ida de'it: subar butaun "Hatama" se perfil existe ona
            ctx["can_add"] = not (cfg.key == "perfil" and cfg.model.objects.exists())
            return ctx

    class CreateV(CfgMixin, CreateView):
        template_name = "portfolio/dashboard/form.html"
        form_class = cfg.form

        def dispatch(self, request, *args, **kwargs):
            if request.user.is_authenticated and cfg.key == "perfil" and cfg.model.objects.exists():
                messages.info(request, "Perfil iha ona. Hadia perfil ne'ebé iha.")
                return redirect(cfg.url_list)
            return super().dispatch(request, *args, **kwargs)

        def get_context_data(self, **kwargs):
            ctx = super().get_context_data(**kwargs)
            ctx["page_title"] = f"Hatama {cfg.singular} foun"
            return ctx

        def form_valid(self, form):
            messages.success(self.request, f"Dadus {cfg.singular} hatama ho susesu.")
            return super().form_valid(form)

        def form_invalid(self, form):
            messages.error(self.request, "Dadus la rai. Favór korrije erro sira iha formuláriu.")
            return super().form_invalid(form)

    class UpdateV(CfgMixin, UpdateView):
        template_name = "portfolio/dashboard/form.html"
        model = cfg.model
        form_class = cfg.form

        def get_context_data(self, **kwargs):
            ctx = super().get_context_data(**kwargs)
            ctx["page_title"] = f"Hadia {cfg.singular}"
            return ctx

        def form_valid(self, form):
            messages.success(self.request, f"Dadus {cfg.singular} hadia ho susesu.")
            return super().form_valid(form)

        def form_invalid(self, form):
            messages.error(self.request, "Dadus la rai. Favór korrije erro sira iha formuláriu.")
            return super().form_invalid(form)

    class DeleteV(CfgMixin, DeleteView):
        template_name = "portfolio/dashboard/confirm_delete.html"
        model = cfg.model

        def get_context_data(self, **kwargs):
            ctx = super().get_context_data(**kwargs)
            ctx["page_title"] = f"Hamoos {cfg.singular}"
            return ctx

        def form_valid(self, form):
            messages.success(self.request, f"Dadus {cfg.singular} hamoos ona.")
            return super().form_valid(form)

    for v in (ListV, CreateV, UpdateV, DeleteV):
        v.cfg = cfg
    return ListV, CreateV, UpdateV, DeleteV


# ---------- Mensajen ----------
class MessageListView(CfgMixin, ListView):
    template_name = "portfolio/dashboard/mensajen_list.html"
    model = ContactMessage
    paginate_by = 10
    cfg = MESSAGE_CFG

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.GET.get("filtru") == "foun":
            qs = qs.filter(is_read=False)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page_title"] = "Jestaun Mensajen"
        ctx["filtru"] = self.request.GET.get("filtru", "")
        return ctx


class MessageDetailView(CfgMixin, DetailView):
    template_name = "portfolio/dashboard/mensajen_detail.html"
    model = ContactMessage
    cfg = MESSAGE_CFG

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page_title"] = "Lee Mensajen"
        return ctx


class MessageMarkReadView(LoginRequiredMixin, View):
    http_method_names = ["post"]

    def post(self, request, pk):
        msg = get_object_or_404(ContactMessage, pk=pk)
        msg.is_read = True
        msg.save(update_fields=["is_read"])
        messages.success(request, "Mensajen marka ona nu'udar lee.")
        return redirect(request.POST.get("next") or "painel_mensajen")


class MessageDeleteView(CfgMixin, DeleteView):
    template_name = "portfolio/dashboard/confirm_delete.html"
    model = ContactMessage
    cfg = MESSAGE_CFG

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page_title"] = "Hamoos Mensajen"
        return ctx

    def form_valid(self, form):
        messages.success(self.request, "Mensajen hamoos ona.")
        return super().form_valid(form)
