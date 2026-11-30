from django.contrib import messages
from django.db.models import Q
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import render
from django.views.generic import CreateView, DetailView, UpdateView

from catalog.forms import MovieForm, MovieSearchForm
from catalog.models import Movie
from filmreviews.utils import DataMixin
from reviews.models import Review, published_movie_annotations


def movie_list(request: HttpRequest) -> HttpResponse:
    movies = Movie.objects.annotate(
        **published_movie_annotations(),
    ).order_by("-average_rating", "title")
    return render(request, "catalog/movie_list.html", {"movies": movies})


class MovieDetailView(DataMixin, DetailView):
    model = Movie
    template_name = "catalog/movie_detail.html"
    context_object_name = "movie"
    pk_url_kwarg = "movie_id"
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def get_queryset(self):
        return Movie.objects.annotate(**published_movie_annotations())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["reviews"] = (
            Review.objects.active()
            .filter(movie=self.object)
            .select_related("user")
            .order_by("-publication_date")
        )
        return self.get_mixin_context(
            context,
            title=f"Фильм: {self.object.title}",
        )

    def get(self, request, *args, **kwargs):
        try:
            self.object = self.get_object()
        except Http404:
            return render(
                request,
                self.template_name,
                {"movie": None, "reviews": []},
                status=404,
            )
        context = self.get_context_data(object=self.object)
        return self.render_to_response(context)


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


class MovieCreateView(DataMixin, CreateView):
    model = Movie
    form_class = MovieForm
    template_name = "catalog/movie_form.html"
    title_page = "Новый фильм"

    def form_valid(self, form):
        messages.success(self.request, "Фильм добавлен.")
        return super().form_valid(form)

    def get_success_url(self):
        return self.object.get_absolute_url()


class MovieUpdateView(DataMixin, UpdateView):
    model = Movie
    form_class = MovieForm
    template_name = "catalog/movie_form.html"
    pk_url_kwarg = "movie_id"
    title_page = "Редактирование фильма"

    def form_valid(self, form):
        messages.success(self.request, "Карточка фильма обновлена.")
        return super().form_valid(form)

    def get_success_url(self):
        return self.object.get_absolute_url()
