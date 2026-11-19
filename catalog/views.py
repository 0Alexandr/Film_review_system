from django.contrib import messages
from django.db.models import Q
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from catalog.forms import MovieForm, MovieSearchForm
from catalog.models import Movie
from reviews.models import Review, published_movie_annotations


def movie_list(request: HttpRequest) -> HttpResponse:
    movies = Movie.objects.annotate(
        **published_movie_annotations(),
    ).order_by("-average_rating", "title")
    return render(request, "catalog/movie_list.html", {"movies": movies})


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
            **published_movie_annotations(),
        ).get(**lookup)
    except Movie.DoesNotExist:
        movie = None
        reviews = []
    else:
        reviews = (
            Review.objects.active()
            .filter(movie=movie)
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
    form = MovieSearchForm(request.GET or None)
    is_submitted = bool(request.GET)
    movies = []
    genre = ""
    query = ""
    min_rating = 0
    if is_submitted and form.is_valid():
        genre = form.cleaned_data.get("genre") or ""
        query = (form.cleaned_data.get("q") or "").strip()
        min_rating = form.cleaned_data.get("min_rating") or 0
        movies = Movie.objects.annotate(**published_movie_annotations())
        if genre:
            movies = movies.filter(genre=genre)
        if query:
            movies = movies.filter(
                Q(title__icontains=query) | Q(director__icontains=query)
            )
        if min_rating:
            movies = movies.filter(average_rating__gte=min_rating)
        movies = movies.order_by("-average_rating", "title")
    return render(
        request,
        "catalog/movie_search.html",
        {
            "form": form,
            "movies": movies,
            "genre": genre,
            "query": query,
            "min_rating": min_rating,
            "is_submitted": is_submitted,
        },
    )


def movie_create(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES)
        if form.is_valid():
            movie = form.save()
            messages.success(request, "Фильм добавлен.")
            return redirect(movie.get_absolute_url())
    else:
        form = MovieForm()
    return render(
        request,
        "catalog/movie_form.html",
        {"form": form, "title": "Новый фильм"},
    )


def movie_update(request: HttpRequest, movie_id: int) -> HttpResponse:
    movie = get_object_or_404(Movie, pk=movie_id)
    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES, instance=movie)
        if form.is_valid():
            movie = form.save()
            messages.success(request, "Карточка фильма обновлена.")
            return redirect(movie.get_absolute_url())
    else:
        form = MovieForm(instance=movie)
    return render(
        request,
        "catalog/movie_form.html",
        {"form": form, "title": f"Изменить «{movie.title}»", "movie": movie},
    )
