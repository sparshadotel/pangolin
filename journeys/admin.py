from django.contrib import admin

from .models import (
    ContactSubmission,
    Destination,
    FAQ,
    GalleryImage,
    Guide,
    ItineraryDay,
    Journey,
    Principle,
    WayToTravel,
)


class DestinationGalleryInline(admin.TabularInline):
    model = GalleryImage
    fk_name = "destination"
    extra = 0


class JourneyGalleryInline(admin.TabularInline):
    model = GalleryImage
    fk_name = "journey"
    extra = 0


class DestinationPrincipleInline(admin.StackedInline):
    model = Principle
    fk_name = "destination"
    extra = 0


class WayPrincipleInline(admin.StackedInline):
    model = Principle
    fk_name = "way"
    extra = 0


class ItineraryDayInline(admin.StackedInline):
    model = ItineraryDay
    extra = 0


@admin.register(WayToTravel)
class WayToTravelAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "order", "published")
    list_editable = ("order", "published")
    list_filter = ("published",)
    search_fields = ("name", "tagline", "overview_body")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [WayPrincipleInline]


@admin.register(Destination)
class DestinationAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "region_kicker", "is_featured", "order", "published")
    list_editable = ("is_featured", "order", "published")
    list_filter = ("published", "is_featured")
    search_fields = ("name", "region_kicker", "tagline", "overview_body")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [DestinationPrincipleInline, DestinationGalleryInline]


@admin.register(Journey)
class JourneyAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "slug",
        "way",
        "destination",
        "duration_days",
        "is_featured",
        "order",
        "published",
    )
    list_editable = ("is_featured", "order", "published")
    list_filter = ("published", "is_featured", "way", "destination")
    search_fields = ("title", "location", "tagline", "overview_body")
    prepopulated_fields = {"slug": ("title",)}
    autocomplete_fields = ("way", "destination")
    inlines = [ItineraryDayInline, JourneyGalleryInline]


@admin.register(Guide)
class GuideAdmin(admin.ModelAdmin):
    list_display = ("title", "order", "published")
    list_editable = ("order", "published")
    list_filter = ("published",)
    search_fields = ("title", "body")


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ("question", "order", "published")
    list_editable = ("order", "published")
    list_filter = ("published",)
    search_fields = ("question", "answer")


@admin.register(ContactSubmission)
class ContactSubmissionAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "interest", "timing", "created_at", "handled")
    list_editable = ("handled",)
    list_filter = ("handled", "interest", "created_at")
    search_fields = ("name", "email", "message")
    readonly_fields = ("name", "email", "interest", "timing", "message", "created_at")
    date_hierarchy = "created_at"

    def has_add_permission(self, request):
        return False
