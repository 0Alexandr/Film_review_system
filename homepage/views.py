from django.db.models import Avg
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

from catalog.models import Movie
from reviews.models import Review, published_movie_annotations


def index(request: HttpRequest) -> HttpResponse:
    published = Review.objects.active()
    statistics = {
        "movies_count": Movie.objects.count(),
        "rated_movies_count": Movie.objects.filter(
            reviews__status=Review.Status.PUBLISHED,
        ).distinct().count(),
        "average_rating": published.aggregate(value=Avg("rating"))["value"],
    }
    top_movies = (
        Movie.objects.annotate(**published_movie_annotations())
        .filter(reviews_count__gt=0)
        .order_by("-average_rating", "title")[:3]
    )
    latest_reviews = published.select_related("movie", "user").order_by(
        "-publication_date", "-id"
    )[:5]
    return render(
        request,
        "homepage/index.html",
        {
            "statistics": statistics,
            "top_movies": top_movies,
            "latest_reviews": latest_reviews,
        },
    )


def page_not_found(request: HttpRequest, exception: Exception) -> HttpResponse:
    return render(request, "404.html", status=404)
