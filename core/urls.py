from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("projects/", views.projects, name="projects"),
    path("projects/<slug:slug>/", views.project_detail, name="project_detail"),
    path("writing/", views.PostListView.as_view(), name="writing"),
    path("writing/new/", views.PostCreateView.as_view(), name="post_create"),
    path("writing/<slug:slug>/", views.PostDetailView.as_view(), name="post_detail"),
    path("writing/<int:pk>/edit/", views.PostUpdateView.as_view(), name="post_update"),
    path("writing/<int:pk>/delete/", views.PostDeleteView.as_view(), name="post_delete"),
    path("contact/", views.contact, name="contact"),
]
