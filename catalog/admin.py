from django.contrib import admin

from catalog.models import Movie
from reviews.models import Review


class ReviewInline(admin.TabularInline):
    model = Review
    extra = 0
    fields = ("user", "rating", "recommended", "publication_date", "text")
    readonly_fields = ("publication_date",)
    ordering = ("-publication_date",)


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ("title", "year", "genre", "director", "title_length")
    list_filter = ("genre", "year")
    search_fields = ("title", "director", "genre")
    ordering = ("title",)
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("title_length",)
    list_per_page = 20
    inlines = (ReviewInline,)
