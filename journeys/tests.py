from django.core import mail
from django.test import TestCase
from django.urls import reverse

from .models import (
    ContactSubmission,
    Destination,
    FAQ,
    Journey,
    WayToTravel,
)


class ModelTests(TestCase):
    def test_slug_urls_and_str(self):
        way = WayToTravel.objects.create(name="Treks", slug="treks")
        dest = Destination.objects.create(name="Everest", slug="everest")
        journey = Journey.objects.create(
            title="Nar Phu Valley Trek", slug="nar-phu-valley-trek", way=way
        )
        self.assertEqual(way.get_absolute_url(), "/ways-to-travel/treks/")
        self.assertEqual(dest.get_absolute_url(), "/destinations/everest/")
        self.assertEqual(journey.get_absolute_url(), "/journeys/nar-phu-valley-trek/")
        self.assertEqual(str(dest), "Everest")
        self.assertEqual(str(journey), "Nar Phu Valley Trek")

    def test_journey_way_relation(self):
        way = WayToTravel.objects.create(name="Treks", slug="treks")
        Journey.objects.create(title="A", slug="a", way=way)
        Journey.objects.create(title="B", slug="b", way=way)
        self.assertEqual(way.journeys.count(), 2)

    def test_unpublished_excluded_from_views(self):
        Destination.objects.create(name="Hidden", slug="hidden", published=False)
        Destination.objects.create(name="Shown", slug="shown", published=True)
        res = self.client.get(reverse("journeys:destination_list"))
        self.assertContains(res, "Shown")
        self.assertNotContains(res, "Hidden")


class ViewSmokeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.way = WayToTravel.objects.create(name="Treks", slug="treks", published=True)
        cls.dest = Destination.objects.create(
            name="Everest", slug="everest", published=True
        )
        cls.journey = Journey.objects.create(
            title="Nar Phu", slug="nar-phu", way=cls.way, published=True
        )
        FAQ.objects.create(question="Is it hard?", answer="<p>No.</p>")

    def test_pages_return_200(self):
        names = [
            ("journeys:home", {}),
            ("journeys:destination_list", {}),
            ("journeys:destination_detail", {"slug": "everest"}),
            ("journeys:way_list", {}),
            ("journeys:way_detail", {"slug": "treks"}),
            ("journeys:journey_detail", {"slug": "nar-phu"}),
            ("journeys:faqs", {}),
            ("journeys:about", {}),
            ("journeys:contact", {}),
        ]
        for name, kwargs in names:
            with self.subTest(name=name):
                res = self.client.get(reverse(name, kwargs=kwargs))
                self.assertEqual(res.status_code, 200)

    def test_unknown_slug_404(self):
        res = self.client.get(
            reverse("journeys:destination_detail", kwargs={"slug": "nope"})
        )
        self.assertEqual(res.status_code, 404)

    def test_way_detail_lists_its_journeys(self):
        res = self.client.get(reverse("journeys:way_detail", kwargs={"slug": "treks"}))
        self.assertContains(res, "Nar Phu")


class ContactFormTests(TestCase):
    def test_get_renders_form(self):
        res = self.client.get(reverse("journeys:contact"))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "csrfmiddlewaretoken")

    def test_valid_post_creates_submission_and_redirects(self):
        res = self.client.post(
            reverse("journeys:contact"),
            {
                "name": "Jane Sherpa",
                "email": "jane@example.com",
                "interest": "Treks",
                "timing": "Oct 2026",
                "message": "I would love to walk slowly through the Khumbu.",
            },
        )
        self.assertRedirects(res, reverse("journeys:contact"))
        self.assertEqual(ContactSubmission.objects.count(), 1)
        sub = ContactSubmission.objects.get()
        self.assertEqual(sub.name, "Jane Sherpa")
        self.assertEqual(sub.interest, "Treks")
        # Notification email queued via the locmem backend during tests.
        self.assertEqual(len(mail.outbox), 1)

    def test_invalid_post_shows_errors_and_saves_nothing(self):
        res = self.client.post(
            reverse("journeys:contact"),
            {"name": "J", "email": "not-an-email", "message": "short"},
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(ContactSubmission.objects.count(), 0)
        self.assertContains(res, "field-error")


class SeedCommandTests(TestCase):
    def test_seed_content_populates_database(self):
        from django.core.management import call_command

        call_command("seed_content", verbosity=0)
        self.assertEqual(Destination.objects.count(), 8)
        self.assertEqual(Journey.objects.count(), 6)
        self.assertEqual(WayToTravel.objects.count(), 6)
        # Every journey is linked to a category and ordered itinerary days exist.
        self.assertEqual(Journey.objects.exclude(way=None).count(), 6)
        nar_phu = Journey.objects.get(slug="nar-phu-valley-trek")
        self.assertEqual(nar_phu.itinerary_days.count(), 6)
        self.assertTrue(nar_phu.gallery.exists())
