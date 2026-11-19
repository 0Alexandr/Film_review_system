from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Avg, Count, Max, Min, Q, Sum
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from catalog.models import Movie
from reviews.forms import ReviewFilterForm, ReviewForm
from reviews.models import Review, User

SORT_FIELDS = {"date": "-publication_date", "rating": "-rating"}


def parse_min_reviews(value: str | None) -> int:
    try:
        return max(int(value or 2), 1)
    except ValueError:
        return 2


def review_list(request: HttpRequest) -> HttpResponse:
    form = ReviewFilterForm(request.GET or None)
    reviews = Review.objects.active().select_related("movie", "user")
    recommended = ""
    sort = "date"
    if form.is_valid():
        movie = form.cleaned_data.get("movie")
        user = form.cleaned_data.get("user")
        recommended = form.cleaned_data.get("recommended") or ""
        publication_date = form.cleaned_data.get("publication_date")
        sort = form.cleaned_data.get("sort") or "date"
        if movie:
            reviews = reviews.filter(movie=movie)
        if user:
            reviews = reviews.filter(user=user)
        if recommended == "1":
            reviews = reviews.filter(recommended=True)
        elif recommended == "0":
            reviews = reviews.filter(recommended=False)
        if publication_date:
            reviews = reviews.filter(publication_date=publication_date)
    reviews = reviews.order_by(
        SORT_FIELDS.get(sort, "-publication_date"), "-id",
    )
    page_obj = Paginator(reviews, 5).get_page(request.GET.get("page"))
    return render(
        request,
        "reviews/review_list.html",
        {
            "form": form,
            "reviews": page_obj,
            "recommended": recommended,
            "sort": sort,
            "page_obj": page_obj,
        },
    )


def review_detail(request: HttpRequest, review_id: int) -> HttpResponse:
    try:
        review = get_object_or_404(
            Review.objects.active().select_related("movie", "user"),
            pk=review_id,
        )
    except Http404:
        review = None
    return render(
        request,
        "reviews/review_detail.html",
        {"review": review},
        status=404 if review is None else 200,
    )


def review_create(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save()
            messages.success(request, "Отзыв опубликован.")
            return redirect("reviews:detail", review.pk)
    else:
        form = ReviewForm(
            initial={"publication_date": timezone.localdate()},
        )
    return render(
        request,
        "reviews/review_form.html",
        {"form": form, "title": "Новый отзыв"},
    )


def review_update(request: HttpRequest, review_id: int) -> HttpResponse:
    review = get_object_or_404(Review.objects.active(), pk=review_id)
    if request.method == "POST":
        form = ReviewForm(request.POST, instance=review)
        if form.is_valid():
            form.save()
            messages.success(request, "Отзыв обновлён.")
            return redirect("reviews:detail", review.pk)
    else:
        form = ReviewForm(instance=review)
    return render(
        request,
        "reviews/review_form.html",
        {
            "form": form,
            "title": f"Изменить отзыв №{review.pk}",
            "review": review,
        },
    )


@require_POST
def review_cancel(request: HttpRequest, review_id: int) -> HttpResponse:
    review = get_object_or_404(Review.objects.active(), pk=review_id)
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
    users = User.objects.values("name").annotate(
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
