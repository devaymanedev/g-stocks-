# ============================================================
# forms.py - App "users"
# Formulaires de connexion et d'inscription pour G-Stocks
# ============================================================

from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Utilisateur


# ============================================================
# Formulaire de connexion
# ============================================================

class FormulaireConnexion(forms.Form):
    """
    Formulaire simple : nom d'utilisateur + mot de passe.
    On n'utilise pas AuthenticationForm de Django pour personnaliser
    les labels et les messages d'erreur en français.
    """

    nom_utilisateur = forms.CharField(
        label="Nom d'utilisateur",
        max_length=150,
        widget=forms.TextInput(attrs={
            'placeholder': "Votre nom d'utilisateur",
            'autofocus': True,
            'id': 'id_nom_utilisateur',
        })
    )

    mot_de_passe = forms.CharField(
        label='Mot de passe',
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Votre mot de passe',
            'id': 'id_mot_de_passe',
        })
    )


# ============================================================
# Formulaire d'inscription (réservé aux clients)
# ============================================================

class FormulaireInscription(UserCreationForm):
    """
    Formulaire d'inscription pour les nouveaux clients.

    Hérite de UserCreationForm qui gère automatiquement :
      - Le champ password1 (mot de passe)
      - Le champ password2 (confirmation du mot de passe)
      - La validation que les deux mots de passe correspondent
      - Le hashage du mot de passe avant sauvegarde en base

    On ajoute les champs supplémentaires de notre modèle Utilisateur.
    """

    # Champ email obligatoire (pas obligatoire dans UserCreationForm par défaut)
    email = forms.EmailField(
        label='Adresse email',
        required=True,
        widget=forms.EmailInput(attrs={
            'placeholder': 'exemple@email.com',
        })
    )

    # Prénom obligatoire pour personnaliser l'expérience
    first_name = forms.CharField(
        label='Prénom',
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': 'Votre prénom',
        })
    )

    # Nom de famille obligatoire
    last_name = forms.CharField(
        label='Nom de famille',
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': 'Votre nom',
        })
    )

    # Téléphone optionnel
    telephone = forms.CharField(
        label='Téléphone',
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': '+33 6 12 34 56 78',
        })
    )

    # Adresse optionnelle
    adresse = forms.CharField(
        label='Adresse',
        required=False,
        widget=forms.Textarea(attrs={
            'placeholder': 'Votre adresse complète',
            'rows': 3,
        })
    )

    class Meta:
        # On précise le modèle et l'ordre des champs dans le formulaire
        model = Utilisateur
        fields = [
            'username',
            'email',
            'first_name',
            'last_name',
            'telephone',
            'adresse',
            'password1',
            'password2',
        ]

    def clean_email(self):
        """
        Validation personnalisée : vérifie que l'email n'est pas déjà utilisé.
        Django appelle automatiquement clean_<nom_champ>() lors de la validation.
        """
        email = self.cleaned_data.get('email')
        if Utilisateur.objects.filter(email=email).exists():
            raise forms.ValidationError(
                'Cette adresse email est déjà utilisée. '
                'Utilisez une autre adresse ou connectez-vous.'
            )
        return email

    def save(self, commit=True):
        """
        Override de save() pour forcer le rôle à 'client'.
        Peu importe ce que l'utilisateur tente d'envoyer, le rôle
        sera toujours 'client' pour ce formulaire.
        """
        # super().save() crée l'objet Utilisateur et hashe le mot de passe
        utilisateur = super().save(commit=False)

        # Forcer le rôle à client — aucun choix possible pour l'utilisateur
        utilisateur.role = Utilisateur.ROLE_CLIENT

        # Copier les champs supplémentaires depuis le formulaire validé
        utilisateur.email = self.cleaned_data['email']
        utilisateur.first_name = self.cleaned_data['first_name']
        utilisateur.last_name = self.cleaned_data['last_name']
        utilisateur.telephone = self.cleaned_data.get('telephone', '')
        utilisateur.adresse = self.cleaned_data.get('adresse', '')

        if commit:
            utilisateur.save()

        return utilisateur
