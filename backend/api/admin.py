from django.contrib import admin

from .models import URL


@admin.register(URL)
class URLAdmin(admin.ModelAdmin):
    list_display = ["shortCode", "url", "accessCount", "created_at"]
    readonly_fields = ["shortCode", "accessCount"]
