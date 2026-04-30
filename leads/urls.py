from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("generate/", views.generate_leads, name="generate_leads"),
    path("upload-csv/", views.upload_csv, name="upload_csv"),
    path("export-csv/", views.export_csv, name="export_csv"),
    path("clear-leads/", views.clear_leads, name="clear_leads"),
    path("home/", views.home, name="home"),
    path("features/", views.features, name="features"),
    path("pricing/", views.pricing, name="pricing"),
    path("contact/", views.contact, name="contact"),
]