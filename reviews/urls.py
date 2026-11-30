from django.urls import path

from reviews import views


app_name = "reviews"

urlpatterns = [
    path("", views.ReviewListView.as_view(), name="list"),
    path("add/", views.ReviewCreateView.as_view(), name="create"),
    path("statistics/", views.statistics, name="statistics"),
    path(
        "<int:review_id>/edit/",
        views.ReviewUpdateView.as_view(),
        name="update",
    ),
    path("<int:review_id>/cancel/", views.review_cancel, name="cancel"),
    path("<int:review_id>/", views.ReviewDetailView.as_view(), name="detail"),
]
