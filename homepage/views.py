from django.db.models import Avg
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.views.generic import TemplateView

from catalog.models import Movie
from reviews.models import Review, published_movie_annotations


class HomePageView(TemplateView):
    """Главная страница: шаблон и данные каталога."""

    template_name = "homepage/index.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        published = Review.objects.active()
        context["statistics"] = {
            "movies_count": Movie.objects.count(),
            "rated_movies_count": Movie.objects.filter(
                reviews__status=Review.Status.PUBLISHED,
            ).distinct().count(),
            "average_rating": published.aggregate(
                value=Avg("rating"),
            )["value"],
        }
        context["top_movies"] = (
            Movie.objects.annotate(**published_movie_annotations())
            .filter(reviews_count__gt=0)
            .order_by("-average_rating", "title")[:3]
        )
        context["latest_reviews"] = published.select_related(
            "movie", "user",
        ).order_by("-publication_date", "-id")[:5]
        return context


def page_not_found(request: HttpRequest, exception: Exception) -> HttpResponse:
    return render(request, "404.html", status=404)
