"""Content models for the Pangolin Journeys site.

Hybrid design: queryable, repeating data lives in typed fields (name, slug,
region, price, ordering), while the consistent-but-prose page sections are
stored as HTML in ``TextField``s and short repeating lists as ``JSONField``s.
This keeps the templates faithful to the original static pages while making
everything editable from the Django admin.
"""

from django.db import models
from django.urls import reverse


class TimeStamped(models.Model):
    """Abstract base adding created/updated bookkeeping."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class WayToTravel(TimeStamped):
    """A category of travel: Treks, Culture, Wildlife, City Tours, etc.

    Drives both the ``ways-to-travel`` index and each category landing page,
    and groups :class:`Journey` records by activity type.
    """

    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, db_index=True)
    kicker = models.CharField(
        max_length=120, blank=True, help_text="Small label above the hero title."
    )
    tagline = models.TextField(blank=True, help_text="Hero intro paragraph.")
    hero_image = models.URLField(max_length=600, blank=True)
    hero_image_alt = models.CharField(max_length=300, blank=True)

    # Facts bar: list of {"label": str, "value": str}.
    facts = models.JSONField(default=list, blank=True)

    overview_kicker = models.CharField(max_length=120, blank=True, default="The Way")
    overview_title = models.CharField(max_length=255, blank=True)
    overview_body = models.TextField(blank=True, help_text="HTML; rendered as-is.")

    at_glance_title = models.CharField(max_length=120, blank=True, default="At a glance")
    at_glance = models.JSONField(default=list, blank=True, help_text="List of strings.")

    slowways_kicker = models.CharField(max_length=120, blank=True, default="Travel Slow")
    slowways_title = models.CharField(max_length=255, blank=True)

    journeys_kicker = models.CharField(max_length=120, blank=True)
    journeys_title = models.CharField(max_length=255, blank=True)

    cta_kicker = models.CharField(max_length=120, blank=True, default="Mix and match")
    cta_title = models.CharField(max_length=255, blank=True)
    cta_body = models.TextField(blank=True)

    # Listing card (ways-to-travel index).
    card_image = models.URLField(max_length=600, blank=True)
    card_image_alt = models.CharField(max_length=300, blank=True)
    card_blurb = models.TextField(blank=True)

    order = models.PositiveIntegerField(default=0, db_index=True)
    published = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "Way to travel"
        verbose_name_plural = "Ways to travel"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("journeys:way_detail", kwargs={"slug": self.slug})


class Destination(TimeStamped):
    """A region of Nepal (Everest, Annapurna, Chitwan, ...)."""

    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, db_index=True)
    region_kicker = models.CharField(
        max_length=120, blank=True, help_text='Hero kicker, e.g. "Khumbu".'
    )

    hero_image = models.URLField(max_length=600, blank=True)
    hero_image_alt = models.CharField(max_length=300, blank=True)
    tagline = models.TextField(blank=True, help_text="Hero paragraph.")

    # Facts bar: list of {"label": str, "value": str}.
    facts = models.JSONField(default=list, blank=True)

    overview_kicker = models.CharField(max_length=120, blank=True, default="The Region")
    overview_title = models.CharField(max_length=255, blank=True)
    overview_body = models.TextField(blank=True, help_text="HTML; rendered as-is.")

    at_glance_title = models.CharField(max_length=120, blank=True, default="At a glance")
    at_glance = models.JSONField(default=list, blank=True, help_text="List of strings.")

    slowways_kicker = models.CharField(max_length=120, blank=True, default="Travel Slow")
    slowways_title = models.CharField(max_length=255, blank=True)

    dont_miss_title = models.CharField(max_length=120, blank=True, default="Don't miss")
    dont_miss = models.JSONField(default=list, blank=True, help_text="List of strings.")
    know_before_title = models.CharField(
        max_length=120, blank=True, default="Know before you go"
    )
    know_before = models.JSONField(default=list, blank=True, help_text="List of strings.")

    cta_kicker = models.CharField(max_length=120, blank=True, default="Travel With Us")
    cta_title = models.CharField(max_length=255, blank=True)
    cta_body = models.TextField(blank=True)

    # Listing tile (destinations index).
    card_meta = models.CharField(
        max_length=200, blank=True, help_text='Tile kicker, e.g. "Solu-Khumbu · 8,849 m".'
    )
    card_blurb = models.TextField(blank=True)
    card_image = models.URLField(max_length=600, blank=True)
    card_image_alt = models.CharField(max_length=300, blank=True)
    # Portrait (3:4) thumbnail used in the home-page carousel.
    thumb_image = models.URLField(max_length=600, blank=True)
    thumb_image_alt = models.CharField(max_length=300, blank=True)

    is_featured = models.BooleanField(
        default=False, help_text="Show as the large feature tile."
    )
    order = models.PositiveIntegerField(default=0, db_index=True)
    published = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "name"]
        indexes = [models.Index(fields=["published", "order"])]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("journeys:destination_detail", kwargs={"slug": self.slug})


class Journey(TimeStamped):
    """A bookable journey / tour detail page."""

    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, unique=True, db_index=True)

    way = models.ForeignKey(
        WayToTravel,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="journeys",
        help_text="Activity category this journey belongs to.",
    )
    destination = models.ForeignKey(
        Destination,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="journeys",
    )

    location = models.CharField(
        max_length=160, blank=True, help_text='e.g. "Nepal, Remote".'
    )
    hero_image = models.URLField(max_length=600, blank=True)
    hero_image_alt = models.CharField(max_length=300, blank=True)
    tagline = models.TextField(blank=True, help_text="Hero paragraph.")

    # Facts bar: list of {"label": str, "value": str}.
    facts = models.JSONField(default=list, blank=True)

    overview_kicker = models.CharField(max_length=120, blank=True, default="The Journey")
    overview_title = models.CharField(max_length=255, blank=True)
    overview_body = models.TextField(blank=True, help_text="HTML; rendered as-is.")

    price_currency = models.CharField(max_length=8, blank=True, default="$")
    price_from = models.PositiveIntegerField(null=True, blank=True)
    price_per = models.CharField(
        max_length=120, blank=True, default="per person · small group"
    )
    highlights = models.JSONField(default=list, blank=True, help_text="List of strings.")

    included_title = models.CharField(
        max_length=120, blank=True, default="What's included"
    )
    whats_included = models.JSONField(default=list, blank=True)
    not_included_title = models.CharField(
        max_length=120, blank=True, default="Not included"
    )
    not_included = models.JSONField(default=list, blank=True)

    cta_kicker = models.CharField(max_length=120, blank=True, default="Ready When You Are")
    cta_title = models.CharField(max_length=255, blank=True)
    cta_body = models.TextField(blank=True)

    # Listing card.
    card_image = models.URLField(max_length=600, blank=True)
    card_image_alt = models.CharField(max_length=300, blank=True)
    # The three meta chips on a journey card, e.g. ["18 Days", "Treks", "5,416 m"].
    card_meta = models.JSONField(default=list, blank=True)
    duration_days = models.PositiveIntegerField(
        null=True, blank=True, db_index=True, help_text="For sorting/filtering."
    )

    is_featured = models.BooleanField(
        default=False, help_text="Show in the home Featured Journeys carousel."
    )
    order = models.PositiveIntegerField(default=0, db_index=True)
    published = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "title"]
        indexes = [
            models.Index(fields=["published", "order"]),
            models.Index(fields=["way", "published"]),
            models.Index(fields=["is_featured", "published"]),
        ]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("journeys:journey_detail", kwargs={"slug": self.slug})


class ItineraryDay(models.Model):
    """A day (or range of days) within a :class:`Journey` itinerary."""

    journey = models.ForeignKey(
        Journey, on_delete=models.CASCADE, related_name="itinerary_days"
    )
    order = models.PositiveIntegerField(default=0)
    days_label = models.CharField(max_length=60, help_text='e.g. "Days 1–2".')
    title = models.CharField(max_length=200)
    body = models.TextField(blank=True)

    class Meta:
        ordering = ["order"]
        indexes = [models.Index(fields=["journey", "order"])]

    def __str__(self):
        return f"{self.journey.slug}: {self.days_label} {self.title}"


class Principle(models.Model):
    """A "travel slowly" principle card, attached to a destination or category."""

    destination = models.ForeignKey(
        Destination,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="principles",
    )
    way = models.ForeignKey(
        WayToTravel,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="principles",
    )
    order = models.PositiveIntegerField(default=0)
    mark = models.CharField(max_length=8, blank=True, help_text='e.g. "01".')
    title = models.CharField(max_length=200)
    body = models.TextField(blank=True)

    class Meta:
        ordering = ["order"]
        indexes = [
            models.Index(fields=["destination", "order"]),
            models.Index(fields=["way", "order"]),
        ]

    def __str__(self):
        return f"{self.mark} {self.title}".strip()


class GalleryImage(models.Model):
    """An image in a destination or journey gallery (remote URL)."""

    destination = models.ForeignKey(
        Destination,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="gallery",
    )
    journey = models.ForeignKey(
        Journey,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="gallery",
    )
    image = models.URLField(max_length=600)
    alt = models.CharField(max_length=300, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]
        indexes = [
            models.Index(fields=["destination", "order"]),
            models.Index(fields=["journey", "order"]),
        ]

    def __str__(self):
        return self.alt or self.image


class Guide(TimeStamped):
    """A pre-trip guide card on the FAQs page."""

    tag = models.CharField(max_length=80, blank=True, help_text='e.g. "Paperwork".')
    title = models.CharField(max_length=200)
    body = models.TextField(blank=True, help_text="HTML; rendered as-is.")
    order = models.PositiveIntegerField(default=0, db_index=True)
    published = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "title"]

    def __str__(self):
        return self.title


class FAQ(TimeStamped):
    """A frequently-asked question."""

    question = models.CharField(max_length=300)
    answer = models.TextField(blank=True, help_text="HTML; rendered as-is.")
    order = models.PositiveIntegerField(default=0, db_index=True)
    published = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "question"]
        verbose_name = "FAQ"
        verbose_name_plural = "FAQs"

    def __str__(self):
        return self.question


class ContactSubmission(models.Model):
    """An inbound enquiry from the contact form."""

    INTEREST_CHOICES = [
        ("Treks", "Treks"),
        ("Culture", "Culture"),
        ("Wildlife", "Wildlife"),
        ("City Tours", "City Tours"),
        ("Experiences", "Experiences"),
        ("Wellness Retreat", "Wellness Retreat"),
        ("Not sure yet", "Not sure yet"),
    ]

    name = models.CharField(max_length=200)
    email = models.EmailField()
    interest = models.CharField(max_length=60, choices=INTEREST_CHOICES, blank=True)
    timing = models.CharField(
        max_length=120, blank=True, help_text='Rough timing, e.g. "Oct 2026".'
    )
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    handled = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["handled", "created_at"])]

    def __str__(self):
        return f"{self.name} <{self.email}> — {self.created_at:%Y-%m-%d}"
