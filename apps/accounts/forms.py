
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm

User = get_user_model()

class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Nom d'utilisateur",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Nom d'utilisateur",
        })
    )

    password = forms.CharField(
        label="Mot de passe",
        widget=forms.PasswordInput(attrs={
            "class": "form-control",
            "placeholder": "Mot de passe",
        })
    )


class AgentCreateForm(UserCreationForm):

    class Meta:
        model = User
        fields = [
            "username",
            "first_name",
            "last_name",
            "email",
            "telephone",
            "departement",
        ]

        widgets = {
            "username": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Nom d'utilisateur",
            }),
            "first_name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Prénom",
            }),
            "last_name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Nom",
            }),
            "email": forms.EmailInput(attrs={
                "class": "form-control",
                "placeholder": "Adresse e-mail",
            }),
            "telephone": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Téléphone",
            }),
            "departement": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Département",
            }),
        }

    def save(self, commit=True):
        user = super().save(commit=False)

        # Un agent n'est pas administrateur
        user.is_staff = False
        user.is_superuser = False

        if commit:
            user.save()

        return user
