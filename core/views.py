from django.conf import settings
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.mail import send_mail
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .ai import similar_projects
from .forms import ContactForm, PostForm
from .models import Category, Post, Project


def home(request):
    projects = Project.objects.select_related("category")[:3]
    return render(request, "core/home.html", {"projects": projects})


def about(request):
    return render(request, "core/about.html")


def projects(request):
    items = Project.objects.select_related("category")
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "").strip()

    if query:
        items = items.filter(Q(title__icontains=query) | Q(summary__icontains=query))
    if category:
        items = items.filter(category__slug=category)

    return render(
        request,
        "core/projects.html",
        {
            "projects": items,
            "categories": Category.objects.all(),
            "query": query,
            "active_category": category,
        },
    )


def project_detail(request, slug):
    project = get_object_or_404(
        Project.objects.select_related("category"), slug=slug
    )
    try:
        related = similar_projects(project)
    except Exception:
        related = []
    return render(
        request,
        "core/project_detail.html",
        {"project": project, "related": related},
    )


class PostListView(ListView):
    model = Post
    template_name = "core/writing.html"
    context_object_name = "posts"
    queryset = Post.objects.select_related("project", "project__category")


class PostDetailView(DetailView):
    model = Post
    template_name = "core/post_detail.html"
    context_object_name = "post"


class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = "core/post_form.html"
    success_url = reverse_lazy("core:writing")

    def form_valid(self, form):
        messages.success(self.request, "Post created.")
        return super().form_valid(form)


class PostUpdateView(LoginRequiredMixin, UpdateView):
    model = Post
    form_class = PostForm
    template_name = "core/post_form.html"
    success_url = reverse_lazy("core:writing")

    def form_valid(self, form):
        messages.success(self.request, "Post updated.")
        return super().form_valid(form)


class PostDeleteView(LoginRequiredMixin, DeleteView):
    model = Post
    template_name = "core/post_confirm_delete.html"
    success_url = reverse_lazy("core:writing")

    def form_valid(self, form):
        messages.success(self.request, "Post deleted.")
        return super().form_valid(form)


def contact(request):
    form = ContactForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        try:
            send_mail(
                subject=f"Portfolio message from {form.cleaned_data['name']}",
                message=form.cleaned_data["message"],
                from_email=form.cleaned_data["email"],
                recipient_list=[settings.CONTACT_EMAIL],
            )
        except Exception:
            messages.error(
                request, "The message could not be sent. Please email me directly."
            )
        else:
            messages.success(request, "Thanks — your message has been sent.")
            return redirect("core:contact")

    return render(request, "core/contact.html", {"form": form})
