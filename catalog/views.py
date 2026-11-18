from django.db.models import Avg, Count, Q
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

from catalog.models import Movie
from reviews.models import Review


def parse_rating(value: str | None) -> float:
    try:
        rating = float(value or 0)
    except ValueError:
        return 0.0
    return min(max(rating, 0.0), 10.0)


def movie_list(request: HttpRequest) -> HttpResponse:
    movies = Movie.objects.annotate(
        reviews_count=Count("reviews"), average_rating=Avg("reviews__rating")
    ).order_by("-average_rating", "title")
    context = {"movies": movies}
    return render(request, "catalog/movie_list.html", context)


def movie_detail(request: HttpRequest, movie_id: int) -> HttpResponse:
    return _render_movie_detail(request, pk=movie_id)


def movie_detail_by_slug(request: HttpRequest, slug: str) -> HttpResponse:
    return _render_movie_detail(request, slug=slug)


def _render_movie_detail(
    request: HttpRequest,
    **lookup: int | str,
) -> HttpResponse:
    try:
        movie = Movie.objects.annotate(
            reviews_count=Count("reviews"),
            average_rating=Avg("reviews__rating"),
        ).get(**lookup)
    except Movie.DoesNotExist:
        movie = None
        reviews = []
    else:
        reviews = (
            Review.objects.filter(movie=movie)
            .select_related("user")
            .order_by("-publication_date")
        )
    return render(
        request,
        "catalog/movie_detail.html",
        {"movie": movie, "reviews": reviews},
        status=404 if movie is None else 200,
    )


def movie_search(request: HttpRequest) -> HttpResponse:
    genre = request.GET.get("genre", "").strip()
    query = request.GET.get("q", "").strip()
    min_rating = parse_rating(request.GET.get("min_rating"))
    is_submitted = bool(request.GET)
    movies = Movie.objects.annotate(
        reviews_count=Count("reviews"), average_rating=Avg("reviews__rating")
    )
    if genre:
        movies = movies.filter(genre=genre)
    if query:
        movies = movies.filter(
            Q(title__icontains=query) | Q(director__icontains=query)
        )
    if min_rating:
        movies = movies.filter(average_rating__gte=min_rating)
    if is_submitted:
        movies = movies.order_by("-average_rating", "title")
    else:
        movies = []
    context = {
        "genres": Movie.objects.order_by("genre")
        .values_list("genre", flat=True)
        .distinct(),
        "movies": movies,
        "genre": genre,
        "query": query,
        "min_rating": min_rating,
        "is_submitted": is_submitted,
    }
    return render(request, "catalog/movie_search.html", context)
