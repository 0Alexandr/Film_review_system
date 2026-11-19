from django.urls import path

from catalog import views


app_name = "catalog"

urlpatterns = [
    path("", views.movie_list, name="list"),
    path("search/", views.movie_search, name="search"),
    path("add/", views.movie_create, name="create"),
    path("<int:movie_id>/edit/", views.movie_update, name="update"),
    path("<int:movie_id>/", views.movie_detail, name="detail"),
    path(
        "slug/<str:slug>/",
        views.movie_detail_by_slug,
        name="detail_by_slug",
    ),
]
