from django.contrib import admin

from .models import Category, Post, Project


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "year", "theme")
    list_filter = ("category", "year", "theme")
    search_fields = ("title", "summary", "stack")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "tag", "project", "published_at")
    list_filter = ("tag", "project")
    search_fields = ("title", "excerpt", "body")
    prepopulated_fields = {"slug": ("title",)}
