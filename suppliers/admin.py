# ============================================================
# admin.py - App "suppliers"
# Configuration de l'admin pour les Fournisseurs
# ============================================================

from django.contrib import admin
from .models import Fournisseur


@admin.register(Fournisseur)
class FournisseurAdmin(admin.ModelAdmin):

    # Colonnes dans la liste des fournisseurs
    list_display = ['nom', 'telephone', 'email', 'delai_livraison', 'contact_nom', 'date_ajout']

    # Filtres disponibles à droite
    list_filter = ['delai_livraison']

    # Champs de recherche
    search_fields = ['nom', 'email', 'contact_nom']

    # Tri par nom par défaut
    ordering = ['nom']

    # Organisation des champs dans le formulaire d'édition
    fieldsets = (
        ('Informations générales', {
            'fields': ('nom', 'email', 'telephone', 'adresse')
        }),
        ('Informations commerciales', {
            'fields': ('delai_livraison', 'contact_nom')
        }),
    )
