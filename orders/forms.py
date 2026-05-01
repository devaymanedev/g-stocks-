# ============================================================
# forms.py - App "orders"
# Formulaires Bootstrap pour Commande
# ============================================================

from django import forms
from .models import Commande

_INPUT  = {'class': 'form-control'}
_SELECT = {'class': 'form-select'}
_AREA   = {'class': 'form-control', 'rows': 3}


class FormulaireCommande(forms.ModelForm):
    """Formulaire complet pour admin et employé."""

    class Meta:
        model  = Commande
        fields = [
            'produit', 'fournisseur', 'quantite',
            'statut', 'date_livraison_prevue',
            'prix_unitaire', 'notes',
        ]
        widgets = {
            'produit':              forms.Select(     attrs=_SELECT),
            'fournisseur':          forms.Select(     attrs=_SELECT),
            'quantite':             forms.NumberInput(attrs={**_INPUT, 'min': '1'}),
            'statut':               forms.Select(     attrs=_SELECT),
            # type="date" affiche un sélecteur de date dans le navigateur
            'date_livraison_prevue': forms.DateInput(attrs={**_INPUT, 'type': 'date'}),
            'prix_unitaire':        forms.NumberInput(attrs={**_INPUT, 'step': '0.01', 'min': '0'}),
            'notes':                forms.Textarea(   attrs=_AREA),
        }
        labels = {
            'produit':               'Produit commandé *',
            'fournisseur':           'Fournisseur *',
            'quantite':              'Quantité commandée *',
            'statut':                'Statut de la commande',
            'date_livraison_prevue': 'Date de livraison prévue',
            'prix_unitaire':         'Prix unitaire (€)',
            'notes':                 'Notes / commentaires',
        }


class FormulaireCommandeClient(forms.ModelForm):
    """
    Formulaire simplifié pour les clients.
    Le fournisseur et le statut sont gérés automatiquement côté serveur.
    """

    class Meta:
        model  = Commande
        fields = ['produit', 'quantite', 'notes']
        widgets = {
            'produit':  forms.Select(     attrs=_SELECT),
            'quantite': forms.NumberInput(attrs={**_INPUT, 'min': '1'}),
            'notes':    forms.Textarea(   attrs={**_AREA,  'placeholder': 'Informations complémentaires...'}),
        }
        labels = {
            'produit':  'Produit souhaité *',
            'quantite': 'Quantité *',
            'notes':    'Remarques',
        }
