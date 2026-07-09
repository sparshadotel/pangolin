from django import forms

from .models import ContactSubmission


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactSubmission
        fields = ["name", "email", "interest", "timing", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Jane Sherpa"}),
            "email": forms.EmailInput(attrs={"placeholder": "you@email.com"}),
            "timing": forms.TextInput(attrs={"placeholder": "e.g. Oct 2026"}),
            "message": forms.Textarea(attrs={"rows": 5}),
        }
        labels = {
            "name": "Your name",
            "interest": "I'm interested in",
            "timing": "Rough timing",
            "message": "Tell us what you're dreaming of",
        }

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        if len(name) < 2:
            raise forms.ValidationError("Please enter your name.")
        return name

    def clean_message(self):
        message = self.cleaned_data["message"].strip()
        if len(message) < 10:
            raise forms.ValidationError(
                "Please tell us a little more so we can help."
            )
        return message
