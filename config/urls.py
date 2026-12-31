from django.urls import path

from tracker import views

urlpatterns = [
    path("", views.overview, name="overview"),
    path("explore/", views.explore, name="explore"),
    path("explore/export.csv", views.export_csv, name="export"),
    path("forecast/", views.forecast, name="forecast"),
    path("milestones/", views.milestones, name="milestones"),
    path("road/", views.road, name="road"),
    path("risks/", views.risks, name="risks"),
    path("about/", views.about, name="about"),
]
