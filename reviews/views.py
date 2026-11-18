from django.core.paginator import Paginator
from django.db.models import Avg, Count, Max, Min, Sum
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

from catalog.models import Movie
from reviews.models import Review, User

VERDICT_FILTERS = {"": "Все", "1": "Рекомендуют", "0": "Не рекомендуют"}
SORT_FIELDS = {"date": "-publication_date", "rating": "-rating"}


def parse_min_reviews(value: str | None) -> int:
    try:
        return max(int(value or 2), 1)
    except ValueError:
        return 2


def review_list(request: HttpRequest) -> HttpResponse:
    recommended = request.GET.get("recommended", "")
    if recommended not in VERDICT_FILTERS:
        recommended = ""
    sort = request.GET.get("sort", "date")
    if sort not in SORT_FIELDS:
        sort = "date"
    reviews = Review.objects.select_related("movie", "user")
    if recommended:
        reviews = reviews.filter(recommended=(recommended == "1"))
    reviews = reviews.order_by(SORT_FIELDS[sort], "-id")
    page_obj = Paginator(reviews, 5).get_page(request.GET.get("page"))
    return render(
        request,
        "reviews/review_list.html",
        {
            "reviews": page_obj,
            "recommended": recommended,
            "sort": sort,
            "verdict_filters": VERDICT_FILTERS,
            "page_obj": page_obj,
        },
    )


def review_detail(request: HttpRequest, review_id: int) -> HttpResponse:
    try:
        review = Review.objects.select_related("movie", "user").get(
            pk=review_id
        )
    except Review.DoesNotExist:
        review = None
    return render(
        request,
        "reviews/review_detail.html",
        {"review": review},
        status=404 if review is None else 200,
    )


def statistics(request: HttpRequest) -> HttpResponse:
    min_reviews = parse_min_reviews(request.GET.get("min_reviews"))
    totals = Review.objects.aggregate(
        reviews_count=Count("id"), average_rating=Avg("rating"),
        min_rating=Min("rating"), max_rating=Max("rating"),
        recommended_count=Sum("recommended"),
    )
    totals["not_recommended_count"] = Review.objects.exclude(
        recommended=True
    ).count()
    genres = Movie.objects.values("genre").annotate(
        movies_count=Count("id", distinct=True),
        reviews_count=Count("reviews"),
        average_rating=Avg("reviews__rating"),
    ).order_by("-movies_count", "genre")
    users = User.objects.values("name").annotate(
        reviews_count=Count("reviews"), average_rating=Avg("reviews__rating"),
        recommended_count=Sum("reviews__recommended"),
    ).order_by("-reviews_count", "name")
    popular_movies = Movie.objects.annotate(
        reviews_count=Count("reviews"), average_rating=Avg("reviews__rating")
    ).filter(reviews_count__gte=min_reviews).order_by("-average_rating")
    return render(request, "reviews/statistics.html", {
        "totals": totals, "genres": genres, "users": users,
        "popular_movies": popular_movies, "min_reviews": min_reviews,
    })
