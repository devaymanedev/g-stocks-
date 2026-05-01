# ============================================================
# forms.py - App "suppliers"
# Formulaire Bootstrap pour Fournisseur
# ============================================================

from django import forms
from .models import Fournisseur

_INPUT  = {'class': 'form-control'}
_AREA   = {'class': 'form-control', 'rows': 3}


class FormulaireFournisseur(forms.ModelForm):

    class Meta:
        model  = Fournisseur
        fields = ['nom', 'telephone', 'email', 'adresse', 'delai_livraison', 'contact_nom']
        widgets = {
            'nom':             forms.TextInput(  attrs={**_INPUT, 'placeholder': 'Nom commercial du fournisseur'}),
            'telephone':       forms.TextInput(  attrs={**_INPUT, 'placeholder': '+33 1 23 45 67 89'}),
            'email':           forms.EmailInput( attrs={**_INPUT, 'placeholder': 'contact@fournisseur.fr'}),
            'adresse':         forms.Textarea(   attrs={**_AREA,  'placeholder': 'Adresse postale complète'}),
            'delai_livraison': forms.NumberInput(attrs={**_INPUT, 'min': '1'}),
            'contact_nom':     forms.TextInput(  attrs={**_INPUT, 'placeholder': 'Prénom Nom du contact'}),
        }
        labels = {
            'nom':             'Nom du fournisseur *',
            'telephone':       'Téléphone *',
            'email':           'Email *',
            'adresse':         'Adresse *',
            'delai_livraison': 'Délai de livraison (jours) *',
            'contact_nom':     'Personne de contact',
        }
