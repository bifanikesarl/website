from django import forms

from .models import ContactMessage, JobApplication


class ContactForm(forms.ModelForm):
    # Champ invisible rempli uniquement par les robots
    website = forms.CharField(required=False)
    consent = forms.BooleanField(required=True)

    class Meta:
        model = ContactMessage
        fields = ["name", "company", "email", "phone", "subject", "message"]

    def is_spam(self):
        return bool(self.data.get("website"))


class JobApplicationForm(forms.ModelForm):
    website = forms.CharField(required=False)
    consent = forms.BooleanField(required=True)

    class Meta:
        model = JobApplication
        fields = ["full_name", "email", "phone", "message", "cv", "cover_letter"]

    def is_spam(self):
        return bool(self.data.get("website"))
