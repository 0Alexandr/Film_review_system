from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from reviews.admin import ReviewInline
from users.models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = (
        "id",
        "username",
        "name",
        "email",
        "is_staff",
        "is_active",
    )
    list_display_links = ("id", "name")
    search_fields = ("username", "name", "email")
    ordering = ("name",)
    list_per_page = 20
    inlines = (ReviewInline,)
    fieldsets = UserAdmin.fieldsets + (
        ("Дополнительная информация", {"fields": ("name",)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Дополнительная информация", {"fields": ("name", "email")}),
    )
