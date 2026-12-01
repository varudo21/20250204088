from django import forms
from django.conf import settings
from django.contrib.auth.forms import AuthenticationForm

from .models import (Certificate, ContactMessage, Education, Experience, Profile,
                     Project, Service, Skill)

TETUM_ERRORS = {
    "required": "Kampu ne'e tenki prense.",
    "invalid": "Valór ne'ebé hatama la válidu.",
    "max_length": "Uza karakter %(limit_value)d de'it (agora iha %(show_value)d).",
    "min_value": "Valór tenki boot ka hanesan %(limit_value)s.",
    "max_value": "Valór tenki ki'ik ka hanesan %(limit_value)s.",
    "invalid_image": "Ficheiru ne'e la'ós imajen válidu.",
    "invalid_extension": "Tipu ficheiru la permite. Uza JPG, PNG ka WEBP.",
    "missing": "Ficheiru la hetan.",
    "empty": "Ficheiru mamuk.",
}


class TetumFormMixin:
    """Hatudu estilu Bootstrap no mensajen erro iha Tetum."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.error_messages.update(TETUM_ERRORS)
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs["class"] = "form-check-input"
            elif isinstance(widget, forms.Select):
                widget.attrs["class"] = "form-select"
            elif isinstance(widget, forms.FileInput):
                widget.attrs["class"] = "form-control"
            else:
                widget.attrs["class"] = "form-control"


def _date():
    return forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")


class ImageValidationMixin:
    def _check_image(self, name):
        image = self.cleaned_data.get(name)
        if image and hasattr(image, "size"):
            limit = settings.MAX_UPLOAD_MB * 1024 * 1024
            if image.size > limit:
                raise forms.ValidationError(
                    f"Imajen boot liu. Tamañu máximu mak {settings.MAX_UPLOAD_MB} MB."
                )
            ext = image.name.rsplit(".", 1)[-1].lower()
            if ext not in {"jpg", "jpeg", "png", "webp"}:
                raise forms.ValidationError("Uza ficheiru JPG, PNG ka WEBP de'it.")
        return image


class ProfileForm(ImageValidationMixin, TetumFormMixin, forms.ModelForm):
    class Meta:
        model = Profile
        exclude = ["created_at", "updated_at"]
        widgets = {
            "photo": forms.FileInput(attrs={"accept": "image/*"}),
            "cv_file": forms.FileInput(attrs={"accept": "application/pdf"}),
            "birth_date": _date(),
            "biography": forms.Textarea(attrs={"rows": 6}),
        }

    def clean_photo(self):
        return self._check_image("photo")

    def clean_cv_file(self):
        cv = self.cleaned_data.get("cv_file")
        if cv and hasattr(cv, "size"):
            if cv.size > 5 * 1024 * 1024:
                raise forms.ValidationError("CV boot liu. Tamañu máximu mak 5 MB.")
            if not cv.name.lower().endswith(".pdf"):
                raise forms.ValidationError("Uza ficheiru PDF de'it.")
        return cv


class EducationForm(TetumFormMixin, forms.ModelForm):
    class Meta:
        model = Education
        fields = "__all__"
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}

    def clean(self):
        data = super().clean()
        start, end = data.get("start_year"), data.get("end_year")
        if start and end and end < start:
            self.add_error("end_year", "Tinan remata labele ki'ik liu tinan hahú.")
        return data


class SkillForm(TetumFormMixin, forms.ModelForm):
    class Meta:
        model = Skill
        fields = "__all__"

    def clean_icon(self):
        icon = self.cleaned_data["icon"].strip()
        if not icon.startswith("bi-"):
            raise forms.ValidationError("Íkonu tenki hahú ho 'bi-' (ezemplu: bi-database).")
        return icon


class ServiceForm(TetumFormMixin, forms.ModelForm):
    class Meta:
        model = Service
        fields = "__all__"
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}

    def clean_icon(self):
        icon = self.cleaned_data["icon"].strip()
        if not icon.startswith("bi-"):
            raise forms.ValidationError("Íkonu tenki hahú ho 'bi-' (ezemplu: bi-globe2).")
        return icon


class CertificateForm(ImageValidationMixin, TetumFormMixin, forms.ModelForm):
    class Meta:
        model = Certificate
        fields = "__all__"
        widgets = {"image": forms.FileInput(attrs={"accept": "image/*"})}

    def clean_image(self):
        return self._check_image("image")


class ProjectForm(ImageValidationMixin, TetumFormMixin, forms.ModelForm):
    class Meta:
        model = Project
        exclude = ["created_at"]
        widgets = {
            "image": forms.FileInput(attrs={"accept": "image/*"}),
            "description": forms.Textarea(attrs={"rows": 5}),
        }

    def clean_image(self):
        return self._check_image("image")


class ExperienceForm(TetumFormMixin, forms.ModelForm):
    class Meta:
        model = Experience
        fields = "__all__"
        widgets = {
            "start_date": _date(),
            "end_date": _date(),
            "description": forms.Textarea(attrs={"rows": 4}),
        }

    def clean(self):
        data = super().clean()
        start, end = data.get("start_date"), data.get("end_date")
        if start and end and end < start:
            self.add_error("end_date", "Data remata labele ki'ik liu data hahú.")
        return data


class ContactForm(TetumFormMixin, forms.ModelForm):
    # Honeypot: ema la haree; bot sei prense.
    website = forms.CharField(required=False, widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}))

    class Meta:
        model = ContactMessage
        fields = ["visitor_name", "visitor_email", "subject", "message"]
        widgets = {
            "visitor_name": forms.TextInput(attrs={"placeholder": "Ita nia naran"}),
            "visitor_email": forms.EmailInput(attrs={"placeholder": "naran@email.com"}),
            "subject": forms.TextInput(attrs={"placeholder": "Assuntu mensajen"}),
            "message": forms.Textarea(attrs={"rows": 6, "placeholder": "Hakerek ita nia mensajen iha ne'e"}),
        }

    def clean_website(self):
        if self.cleaned_data.get("website"):
            raise forms.ValidationError("Spam deteta.")
        return ""

    def clean_message(self):
        msg = self.cleaned_data["message"].strip()
        if len(msg) < 10:
            raise forms.ValidationError("Mensajen tenki iha karakter 10 ka liu.")
        return msg


class LoginForm(AuthenticationForm):
    error_messages = {
        "invalid_login": "Naran utilizadór ka password la loos. Koko fali.",
        "inactive": "Konta ne'e la ativu.",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Naran utilizadór"
        self.fields["password"].label = "Password"
        self.fields["username"].error_messages.update(TETUM_ERRORS)
        self.fields["password"].error_messages.update(TETUM_ERRORS)
        self.fields["username"].widget.attrs.update({"class": "form-control", "autofocus": True, "placeholder": "Naran utilizadór"})
        self.fields["password"].widget.attrs.update({"class": "form-control", "placeholder": "Password"})
