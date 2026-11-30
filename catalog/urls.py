from django.urls import path

from catalog import views


app_name = "catalog"

urlpatterns = [
    path("", views.movie_list, name="list"),
    path("search/", views.movie_search, name="search"),
    path("add/", views.MovieCreateView.as_view(), name="create"),
    path(
        "<int:movie_id>/edit/",
        views.MovieUpdateView.as_view(),
        name="update",
    ),
    path("<int:movie_id>/", views.MovieDetailView.as_view(), name="detail"),
    path(
        "slug/<str:slug>/",
        views.MovieDetailView.as_view(),
        name="detail_by_slug",
    ),
]
