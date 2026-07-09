"""Seed the database from the JSON content extracted from the original site.

Idempotent: re-running updates existing records (matched by slug) and rebuilds
their child rows (principles, gallery images, itinerary days). Safe to run on a
fresh database or to refresh content.

    python manage.py seed_content
"""

import json
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from journeys.models import (
    Destination,
    FAQ,
    GalleryImage,
    Guide,
    ItineraryDay,
    Journey,
    Principle,
    WayToTravel,
)

SEED_DIR = Path(__file__).resolve().parents[2] / "seed_data"


def load(name):
    with open(SEED_DIR / f"{name}.json", encoding="utf-8") as fh:
        return json.load(fh)


class Command(BaseCommand):
    help = "Seed destinations, journeys, ways-to-travel, guides and FAQs from seed_data/*.json"

    @transaction.atomic
    def handle(self, *args, **options):
        self._seed_ways()
        self._seed_destinations()
        self._seed_journeys()
        self._seed_guides()
        self._seed_faqs()
        self.stdout.write(self.style.SUCCESS("Seed complete."))

    def _seed_ways(self):
        for row in load("ways"):
            principles = row.pop("principles", [])
            way, _ = WayToTravel.objects.update_or_create(
                slug=row["slug"], defaults=row
            )
            way.principles.all().delete()
            for i, p in enumerate(principles):
                Principle.objects.create(way=way, order=i, **p)
        self.stdout.write(f"  ways: {WayToTravel.objects.count()}")

    def _seed_destinations(self):
        for row in load("destinations"):
            principles = row.pop("principles", [])
            gallery = row.pop("gallery", [])
            dest, _ = Destination.objects.update_or_create(
                slug=row["slug"], defaults=row
            )
            dest.principles.all().delete()
            dest.gallery.all().delete()
            for i, p in enumerate(principles):
                Principle.objects.create(destination=dest, order=i, **p)
            for i, img in enumerate(gallery):
                GalleryImage.objects.create(destination=dest, order=i, **img)
        self.stdout.write(f"  destinations: {Destination.objects.count()}")

    def _seed_journeys(self):
        for row in load("journeys"):
            itinerary = row.pop("itinerary", [])
            gallery = row.pop("gallery", [])
            way_slug = row.pop("way_slug", None)
            dest_slug = row.pop("destination_slug", None)
            row["way"] = WayToTravel.objects.filter(slug=way_slug).first()
            row["destination"] = (
                Destination.objects.filter(slug=dest_slug).first() if dest_slug else None
            )
            journey, _ = Journey.objects.update_or_create(
                slug=row["slug"], defaults=row
            )
            journey.itinerary_days.all().delete()
            journey.gallery.all().delete()
            for i, day in enumerate(itinerary):
                ItineraryDay.objects.create(journey=journey, order=i, **day)
            for i, img in enumerate(gallery):
                GalleryImage.objects.create(journey=journey, order=i, **img)
        self.stdout.write(f"  journeys: {Journey.objects.count()}")

    def _seed_guides(self):
        for row in load("guides"):
            Guide.objects.update_or_create(title=row["title"], defaults=row)
        self.stdout.write(f"  guides: {Guide.objects.count()}")

    def _seed_faqs(self):
        for row in load("faqs"):
            FAQ.objects.update_or_create(question=row["question"], defaults=row)
        self.stdout.write(f"  faqs: {FAQ.objects.count()}")
