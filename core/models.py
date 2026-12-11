from django.db import models
from django.utils import timezone


class Category(models.Model):
    name = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Project(models.Model):
    THEMES = [
        ("blue", "Blue"),
        ("lime", "Lime"),
        ("peach", "Peach"),
        ("lilac", "Lilac"),
    ]

    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="projects"
    )
    title = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    year = models.PositiveIntegerField()
    role = models.CharField(max_length=80)
    summary = models.CharField(max_length=200)
    problem = models.TextField()
    approach = models.TextField()
    outcome = models.TextField()
    stack = models.CharField(
        max_length=200, help_text="Comma-separated, e.g. Django, CSS, SQLite"
    )
    theme = models.CharField(max_length=20, choices=THEMES, default="blue")
    cover = models.ImageField(upload_to="projects/", blank=True)

    class Meta:
        ordering = ["-year", "title"]

    def __str__(self):
        return self.title

    @property
    def stack_list(self):
        return [item.strip() for item in self.stack.split(",") if item.strip()]


class Post(models.Model):
    project = models.ForeignKey(
        Project,
        on_delete=models.SET_NULL,
        related_name="posts",
        null=True,
        blank=True,
    )
    title = models.CharField(max_length=160)
    slug = models.SlugField(unique=True)
    excerpt = models.CharField(max_length=240, blank=True)
    body = models.TextField()
    tag = models.CharField(max_length=40)
    cover = models.ImageField(upload_to="posts/", blank=True)
    published_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-published_at"]

    def __str__(self):
        return self.title
