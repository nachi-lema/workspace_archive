from django import forms
from django.contrib.auth import get_user_model
from .models import PermissionLevel

User = get_user_model()


class ShareForm(forms.Form):
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Identifiant de l'agent"}),
    )
    level = forms.ChoiceField(
        choices=PermissionLevel.choices,
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    def clean_username(self):
        username = self.cleaned_data["username"]
        try:
            return User.objects.get(username=username)
        except User.DoesNotExist:
            raise forms.ValidationError("Aucun agent ne porte ce nom.")