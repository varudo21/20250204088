from django.contrib import admin

from .models import (Certificate, ContactMessage, Education, Experience, Profile,
                     Project, Service, Skill)

for model in (Profile, Education, Skill, Project, Experience, Service, Certificate, ContactMessage):
    admin.site.register(model)
