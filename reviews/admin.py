from django.contrib import admin

from reviews.models import Review


class ReviewInline(admin.TabularInline):
    model = Review
    extra = 0
    fields = ("movie", "rating", "recommended", "publication_date", "text")
    readonly_fields = ("publication_date",)
    ordering = ("-publication_date",)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "movie",
        "user",
        "rating",
        "recommended",
        "status",
        "publication_date",
    )
    list_filter = (
        "status",
        "recommended",
        "publication_date",
        "movie__genre",
    )
    search_fields = ("movie__title", "user__name", "text")
    ordering = ("-publication_date", "-id")
    list_select_related = ("movie", "user")
    autocomplete_fields = ("movie", "user")
    list_per_page = 25
