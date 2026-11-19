from django.urls import path

from reviews import views


app_name = "reviews"

urlpatterns = [
    path("", views.review_list, name="list"),
    path("add/", views.review_create, name="create"),
    path("statistics/", views.statistics, name="statistics"),
    path("<int:review_id>/edit/", views.review_update, name="update"),
    path("<int:review_id>/cancel/", views.review_cancel, name="cancel"),
    path("<int:review_id>/", views.review_detail, name="detail"),
]
