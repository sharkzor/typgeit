from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("oefening/<slug:slug>/", views.exercise_detail, name="exercise"),
    path("oefening/<slug:slug>/resultaat/", views.save_result, name="save_result"),
    path("oefening/<slug:slug>/verder/", views.advance_step, name="advance_step"),
    path("herhalen/", views.practice_hub, name="practice"),
    path("eindopdracht/", views.exam_start, name="exam_start"),
    path("diploma/", views.diploma, name="diploma"),
    path("voortgang/", views.progress, name="progress"),
    path("voortgang/wissen/", views.reset_progress, name="reset_progress"),
    path("voortgang/wissen/module/<int:module>/", views.reset_module, name="reset_module"),
    path("uitleg/", views.explanation, name="explanation"),
    path("privacy/", views.privacy, name="privacy"),
    path("account/verwijderen/", views.delete_account, name="delete_account"),
    path("healthz", views.healthz, name="healthz"),
]
