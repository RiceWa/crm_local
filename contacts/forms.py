from django import forms
from .models import Contact

class ContactForm (forms.ModelForm):

    version = forms.IntegerField(widget=forms.HiddenInput, required=False) # Hide the Version #

    class Meta:
        model = Contact
        fields = ["name", "company", "email", "phone", "status"]