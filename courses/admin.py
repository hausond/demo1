from django.contrib import admin

from .models import Application, Review, User

admin.site.register(User)
admin.site.register(Application)
admin.site.register(Review)
