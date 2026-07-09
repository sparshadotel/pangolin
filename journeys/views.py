from django.contrib import messages
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .forms import ContactForm
from .models import (
    Destination,
    FAQ,
    Guide,
    Journey,
    WayToTravel,
)


def home(request):
    context = {
        "destinations": Destination.objects.filter(published=True),
        "ways": WayToTravel.objects.filter(published=True),
        "featured_journeys": Journey.objects.filter(
            published=True, is_featured=True
        ).select_related("way"),
    }
    return render(request, "journeys/home.html", context)


def destination_list(request):
    destinations = Destination.objects.filter(published=True)
    featured = destinations.filter(is_featured=True).first()
    others = destinations.exclude(pk=featured.pk) if featured else destinations
    context = {
        "featured": featured,
        "destinations": others,
        "journeys": Journey.objects.filter(
            published=True, is_featured=True
        ).select_related("way"),
    }
    return render(request, "journeys/destination_list.html", context)


def destination_detail(request, slug):
    destination = get_object_or_404(
        Destination.objects.prefetch_related("principles", "gallery"),
        slug=slug,
        published=True,
    )
    context = {
        "destination": destination,
        "journeys": destination.journeys.filter(published=True).select_related("way"),
    }
    return render(request, "journeys/destination_detail.html", context)


def way_list(request):
    return render(
        request,
        "journeys/way_list.html",
        {"ways": WayToTravel.objects.filter(published=True)},
    )


def way_detail(request, slug):
    way = get_object_or_404(
        WayToTravel.objects.prefetch_related("principles"), slug=slug, published=True
    )
    context = {
        "way": way,
        "journeys": way.journeys.filter(published=True).select_related("destination"),
    }
    return render(request, "journeys/way_detail.html", context)


def journey_detail(request, slug):
    journey = get_object_or_404(
        Journey.objects.select_related("way", "destination").prefetch_related(
            "itinerary_days", "gallery"
        ),
        slug=slug,
        published=True,
    )
    return render(request, "journeys/journey_detail.html", {"journey": journey})


def faqs(request):
    context = {
        "guides": Guide.objects.filter(published=True),
        "faqs": FAQ.objects.filter(published=True),
    }
    return render(request, "journeys/faqs.html", context)


def about(request):
    return render(request, "journeys/about.html")


@require_http_methods(["GET", "POST"])
def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            submission = form.save()
            _notify(submission)
            messages.success(
                request,
                "Thank you — your message is on its way. We'll be in touch soon.",
            )
            return redirect("journeys:contact")
    else:
        form = ContactForm()
    return render(request, "journeys/contact.html", {"form": form})


def _notify(submission):
    """Send a best-effort notification email; never block the response on it."""
    from django.conf import settings

    send_mail(
        subject=f"New enquiry from {submission.name}",
        message=(
            f"Name: {submission.name}\n"
            f"Email: {submission.email}\n"
            f"Interest: {submission.interest}\n"
            f"Timing: {submission.timing}\n\n"
            f"{submission.message}"
        ),
        from_email=None,
        recipient_list=[settings.CONTACT_NOTIFY_EMAIL],
        fail_silently=True,
    )
