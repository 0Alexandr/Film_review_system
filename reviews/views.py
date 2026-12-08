from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Avg, Count, Max, Min, Q, Sum
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from catalog.models import Movie
from filmreviews.utils import DataMixin
from reviews.forms import ReviewFilterForm, ReviewForm
from reviews.models import Review


def parse_min_reviews(value: str | None) -> int:
    try:
        return max(int(value or 2), 1)
    except ValueError:
        return 2


class ReviewListView(LoginRequiredMixin, DataMixin, ListView):
    model = Review
    template_name = "reviews/review_list.html"
    context_object_name = "reviews"
    # Пустой фильтр показывает страницу, а не ошибку 404.
    allow_empty = True
    title_page = "Список отзывов"
    extra_context = {
        "page_description": "Просмотр и фильтрация опубликованных отзывов",
    }

    def get_queryset(self):
        """Активные отзывы с фильтрами и сортировкой из GET-запроса."""
        self.filter_form = ReviewFilterForm(self.request.GET or None)
        self.filter_valid = (
            self.filter_form.is_bound and self.filter_form.is_valid()
        )
        self.sort = "date"
        reviews = Review.objects.active().filter(
            user=self.request.user,
        ).select_related("movie", "user")
        if self.filter_valid:
            data = self.filter_form.cleaned_data
            self.sort = data.get("sort") or "date"
            movie = data.get("movie")
            recommended = data.get("recommended") or ""
            publication_date = data.get("publication_date")
            if movie:
                reviews = reviews.filter(movie=movie)
            if recommended == "1":
                reviews = reviews.filter(recommended=True)
            elif recommended == "0":
                reviews = reviews.filter(recommended=False)
            if publication_date:
                reviews = reviews.filter(publication_date=publication_date)
        sort_fields = {
            "date": "-publication_date",
            "rating": "-rating",
        }
        sort_field = sort_fields.get(self.sort, "-publication_date")
        return reviews.order_by(sort_field, "-id")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["total_reviews"] = self.get_queryset().count()
        context["form"] = self.filter_form
        context["sort"] = self.sort
        if self.filter_form.is_bound and not self.filter_valid:
            context["error"] = "Проверьте введённые значения фильтров."
        else:
            context["error"] = None
        return context


class ReviewDetailView(LoginRequiredMixin, DataMixin, DetailView):
    model = Review
    template_name = "reviews/review_detail.html"
    context_object_name = "review"
    pk_url_kwarg = "review_id"

    def get_queryset(self):
        return (
            Review.objects.active()
            .filter(user=self.request.user)
            .select_related("movie", "user")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(
            context,
            title=f"Отзыв №{self.object.pk}",
        )

    def get(self, request, *args, **kwargs):
        try:
            self.object = self.get_object()
        except Http404:
            return render(
                request,
                self.template_name,
                {"review": None},
                status=404,
            )
        context = self.get_context_data(object=self.object)
        return self.render_to_response(context)


class ReviewCreateView(LoginRequiredMixin, DataMixin, CreateView):
    model = Review
    form_class = ReviewForm
    template_name = "reviews/review_form.html"
    title_page = "Создание отзыва"

    def get_initial(self):
        initial = super().get_initial()
        initial.setdefault("publication_date", timezone.localdate())
        return initial

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["author"] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Отзыв опубликован.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("reviews:detail", args=[self.object.pk])


class ReviewUpdateView(LoginRequiredMixin, DataMixin, UpdateView):
    model = Review
    form_class = ReviewForm
    template_name = "reviews/review_form.html"
    pk_url_kwarg = "review_id"
    title_page = "Редактирование отзыва"

    def get_queryset(self):
        return Review.objects.active().filter(user=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, "Отзыв обновлён.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("reviews:detail", args=[self.object.pk])


@login_required
@require_POST
def review_cancel(request: HttpRequest, review_id: int) -> HttpResponse:
    review = get_object_or_404(
        Review.objects.active(),
        pk=review_id,
        user=request.user,
    )
    review.cancel()
    messages.success(
        request,
        "Отзыв отменён. Запись осталась в базе и больше не занимает фильм.",
    )
    return redirect("reviews:list")


def statistics(request: HttpRequest) -> HttpResponse:
    min_reviews = parse_min_reviews(request.GET.get("min_reviews"))
    published = Review.objects.active()
    published_filter = Q(reviews__status=Review.Status.PUBLISHED)
    totals = published.aggregate(
        reviews_count=Count("id"), average_rating=Avg("rating"),
        min_rating=Min("rating"), max_rating=Max("rating"),
        recommended_count=Sum("recommended"),
    )
    totals["not_recommended_count"] = published.exclude(
        recommended=True
    ).count()
    genres = Movie.objects.values("genre").annotate(
        movies_count=Count("id", distinct=True),
        reviews_count=Count("reviews", filter=published_filter),
        average_rating=Avg("reviews__rating", filter=published_filter),
    ).order_by("-movies_count", "genre")
    users = get_user_model().objects.values("name").annotate(
        reviews_count=Count("reviews", filter=published_filter),
        average_rating=Avg("reviews__rating", filter=published_filter),
        recommended_count=Count(
            "reviews",
            filter=published_filter & Q(reviews__recommended=True),
        ),
    ).order_by("-reviews_count", "name")
    popular_movies = Movie.objects.annotate(
        reviews_count=Count("reviews", filter=published_filter),
        average_rating=Avg("reviews__rating", filter=published_filter),
    ).filter(reviews_count__gte=min_reviews).order_by("-average_rating")
    return render(request, "reviews/statistics.html", {
        "totals": totals, "genres": genres, "users": users,
        "popular_movies": popular_movies, "min_reviews": min_reviews,
    })
