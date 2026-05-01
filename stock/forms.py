# ============================================================
# forms.py - App "stock"
# Formulaires Bootstrap pour Catégorie, Produit, MouvementStock
# ============================================================

from django import forms
from .models import Categorie, Produit, MouvementStock

# Constantes Bootstrap réutilisées sur tous les widgets
_INPUT  = {'class': 'form-control'}
_SELECT = {'class': 'form-select'}
_AREA   = {'class': 'form-control', 'rows': 3}


# ============================================================
# Formulaire Catégorie
# ============================================================

class FormulaireCategorie(forms.ModelForm):

    class Meta:
        model  = Categorie
        fields = ['nom', 'description']
        widgets = {
            'nom':         forms.TextInput(attrs={**_INPUT,  'placeholder': 'Ex : Électronique'}),
            'description': forms.Textarea (attrs={**_AREA,   'placeholder': 'Description optionnelle'}),
        }
        labels = {
            'nom':         'Nom de la catégorie *',
            'description': 'Description',
        }


# ============================================================
# Formulaire Produit
# ============================================================

class FormulaireProduit(forms.ModelForm):
    """
    On exclut le champ 'image' pour l'instant (Phase 4).
    On exclut 'date_ajout' et 'date_modification' (auto_now).
    """

    class Meta:
        model  = Produit
        fields = [
            'nom', 'description', 'reference',
            'prix', 'quantite', 'seuil_alerte',
            'categorie', 'fournisseur', 'emplacement',
        ]
        widgets = {
            'nom':          forms.TextInput(  attrs={**_INPUT,  'placeholder': 'Nom du produit'}),
            'description':  forms.Textarea(   attrs={**_AREA,   'placeholder': 'Description optionnelle'}),
            'reference':    forms.TextInput(  attrs={**_INPUT,  'placeholder': 'Ex : REF-001'}),
            'prix':         forms.NumberInput(attrs={**_INPUT,  'step': '0.01', 'min': '0'}),
            'quantite':     forms.NumberInput(attrs={**_INPUT,  'min': '0'}),
            'seuil_alerte': forms.NumberInput(attrs={**_INPUT,  'min': '0'}),
            'categorie':    forms.Select(     attrs=_SELECT),
            'fournisseur':  forms.Select(     attrs=_SELECT),
            'emplacement':  forms.TextInput(  attrs={**_INPUT,  'placeholder': 'Ex : Rayon A - Étagère 3'}),
        }
        labels = {
            'nom':          'Nom du produit *',
            'reference':    'Référence',
            'prix':         'Prix unitaire (€) *',
            'quantite':     'Quantité en stock *',
            'seuil_alerte': "Seuil d'alerte",
            'categorie':    'Catégorie *',
            'fournisseur':  'Fournisseur',
            'emplacement':  'Emplacement (entrepôt)',
        }


# ============================================================
# Formulaire Mouvement de stock
# ============================================================

class FormulaireMouvement(forms.ModelForm):
    """
    On n'inclut pas 'effectue_par' : il sera automatiquement
    rempli avec l'utilisateur connecté dans la vue.
    """

    class Meta:
        model  = MouvementStock
        fields = ['produit', 'type_mouvement', 'quantite', 'motif']
        widgets = {
            'produit':        forms.Select(     attrs=_SELECT),
            'type_mouvement': forms.Select(     attrs=_SELECT),
            'quantite':       forms.NumberInput(attrs={**_INPUT, 'min': '1'}),
            'motif':          forms.Textarea(   attrs={**_AREA,  'placeholder': 'Ex : Réception commande #5'}),
        }
        labels = {
            'produit':        'Produit concerné *',
            'type_mouvement': 'Type de mouvement *',
            'quantite':       'Quantité *',
            'motif':          'Motif / commentaire',
        }
