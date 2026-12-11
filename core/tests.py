from unittest.mock import patch

from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse

from .ai import similar_projects
from .models import Category, Post, Project


class PortfolioPageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.web = Category.objects.create(name="Web app", slug="web-app")
        cls.brand = Category.objects.create(name="Brand", slug="brand")
        cls.project = Project.objects.create(
            category=cls.web,
            title="Northline",
            slug="northline",
            year=2026,
            role="Design & frontend",
            summary="A calmer way to plan field work.",
            problem="Notes were spread across tools.",
            approach="One simple workflow.",
            outcome="Fewer missed handovers.",
            stack="Django, CSS",
            theme="blue",
        )
        cls.other_project = Project.objects.create(
            category=cls.brand,
            title="Kindred Studio",
            slug="kindred-studio",
            year=2025,
            role="Brand & web",
            summary="A warm identity for a small studio.",
            problem="Inconsistent online presence.",
            approach="A simple wordmark and page template.",
            outcome="A clearer story.",
            stack="Brand, Web",
            theme="peach",
        )
        cls.post = Post.objects.create(
            project=cls.project,
            title="Start with one page",
            slug="start-with-one-page",
            excerpt="Keep the first version small.",
            body="A portfolio has one job: explain the work clearly.",
            tag="Process",
        )

    def test_public_pages_return_200(self):
        names = ["core:home", "core:about", "core:projects", "core:writing", "core:contact"]
        for name in names:
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_detail_pages_return_200(self):
        self.assertEqual(
            self.client.get(
                reverse("core:project_detail", args=[self.project.slug])
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(
                reverse("core:post_detail", args=[self.post.slug])
            ).status_code,
            200,
        )

    def test_dynamic_content_is_rendered(self):
        response = self.client.get(reverse("core:projects"))
        self.assertContains(response, "Northline")
        self.assertContains(response, "Kindred Studio")

    def test_project_search_and_filter(self):
        response = self.client.get(reverse("core:projects"), {"q": "north"})
        self.assertContains(response, "Northline")
        self.assertNotContains(response, "Kindred Studio")

        response = self.client.get(
            reverse("core:projects"), {"category": "brand"}
        )
        self.assertContains(response, "Kindred Studio")
        self.assertNotContains(response, "Northline")

    def test_unknown_project_uses_404_page(self):
        response = self.client.get("/projects/does-not-exist/")
        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, "404.html")

    def test_ai_recommendation_returns_other_project(self):
        related = similar_projects(self.project)
        self.assertEqual(len(related), 1)
        self.assertEqual(related[0][0], self.other_project)
        self.assertIsInstance(related[0][1], int)

    def test_ai_section_is_rendered(self):
        response = self.client.get(
            reverse("core:project_detail", args=[self.project.slug])
        )
        self.assertContains(response, "Related work")
        self.assertContains(response, "AI recommended")

    @patch("core.views.similar_projects", side_effect=Exception("model error"))
    def test_project_page_survives_ai_error(self, mocked):
        response = self.client.get(
            reverse("core:project_detail", args=[self.project.slug])
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Related work")

    def test_post_crud_requires_login(self):
        response = self.client.get(reverse("core:post_create"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_post_crud_flow(self):
        user = User.objects.create_user("writer", password="test-pass-123")
        self.client.force_login(user)

        data = {
            "title": "New note",
            "slug": "new-note",
            "excerpt": "A short note.",
            "body": "The full note.",
            "tag": "Notes",
            "project": self.project.pk,
            "cover": "",
        }
        response = self.client.post(reverse("core:post_create"), data, follow=True)
        self.assertContains(response, "Post created.")
        post = Post.objects.get(slug="new-note")

        data["title"] = "Updated note"
        response = self.client.post(
            reverse("core:post_update", args=[post.pk]), data, follow=True
        )
        self.assertContains(response, "Post updated.")
        post.refresh_from_db()
        self.assertEqual(post.title, "Updated note")

        response = self.client.post(
            reverse("core:post_delete", args=[post.pk]), follow=True
        )
        self.assertContains(response, "Post deleted.")
        self.assertFalse(Post.objects.filter(pk=post.pk).exists())

    @override_settings(
        EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend"
    )
    def test_contact_form_sends_email_and_shows_message(self):
        data = {
            "name": "Test User",
            "email": "test@example.com",
            "message": "A small project idea.",
        }
        response = self.client.post(reverse("core:contact"), data, follow=True)
        self.assertContains(response, "Thanks")
        self.assertEqual(len(mail.outbox), 1)

    @override_settings(
        EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend"
    )
    def test_invalid_contact_form_does_not_send(self):
        response = self.client.post(
            reverse("core:contact"),
            {"name": "Test", "email": "not-an-email", "message": "Hello"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 0)

    def test_login_page_returns_200(self):
        self.assertEqual(self.client.get(reverse("login")).status_code, 200)


class SeedFixtureTests(TestCase):
    fixtures = ["seed"]

    def test_fixture_has_expected_records(self):
        self.assertEqual(Category.objects.count(), 3)
        self.assertEqual(Project.objects.count(), 4)
        self.assertEqual(Post.objects.count(), 5)
