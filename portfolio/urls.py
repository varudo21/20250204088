from django.urls import path

from . import views

urlpatterns = [
    path("", views.HomeView.as_view(), name="inisiu"),
    path("kona-ba-hau/", views.AboutView.as_view(), name="kona_ba_hau"),
    path("edukasaun/", views.EducationView.as_view(), name="edukasaun"),
    path("abilidade/", views.SkillsView.as_view(), name="abilidade"),
    path("projetu/", views.ProjectsView.as_view(), name="projetu"),
    path("sertifikadu/", views.CertificateView.as_view(), name="sertifikadu"),
    path("esperiensia/", views.ExperienceView.as_view(), name="esperiensia"),
    path("kontaktu/", views.ContactView.as_view(), name="kontaktu"),
]
