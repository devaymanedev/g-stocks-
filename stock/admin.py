# ============================================================
# admin.py - App "stock"
# Configuration de l'admin pour Categorie, Produit, MouvementStock
# ============================================================

from django.contrib import admin
from .models import Categorie, Produit, MouvementStock


@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):

    # Colonnes dans la liste des catégories
    list_display = ['nom', 'description', 'date_creation']

    # Recherche par nom
    search_fields = ['nom']

    ordering = ['nom']


# Méthode personnalisée pour afficher l'état d'alerte dans la liste
def alerte_stock(obj):
    """Affiche 'OUI' en rouge si le produit est en alerte de stock bas."""
    if obj.est_en_alerte():
        return '⚠️ OUI'
    return 'Non'

alerte_stock.short_description = 'Alerte stock'


@admin.register(Produit)
class ProduitAdmin(admin.ModelAdmin):

    # Colonnes dans la liste des produits
    list_display = ['nom', 'reference', 'categorie', 'fournisseur', 'prix', 'quantite', 'seuil_alerte', alerte_stock, 'emplacement']

    # Filtres dans la colonne de droite
    list_filter = ['categorie', 'fournisseur']

    # Champs de recherche
    search_fields = ['nom', 'reference', 'description']

    # Permet de modifier le prix et la quantité directement dans la liste
    list_editable = ['prix', 'quantite']

    # Organisation des champs dans le formulaire de modification
    fieldsets = (
        ('Informations générales', {
            'fields': ('nom', 'reference', 'description', 'image')
        }),
        ('Stock et prix', {
            'fields': ('prix', 'quantite', 'seuil_alerte', 'emplacement')
        }),
        ('Classification', {
            'fields': ('categorie', 'fournisseur')
        }),
    )

    ordering = ['nom']


@admin.register(MouvementStock)
class MouvementStockAdmin(admin.ModelAdmin):

    # Colonnes dans la liste
    list_display = ['date_mouvement', 'produit', 'type_mouvement', 'quantite', 'motif', 'effectue_par']

    # Filtres par type de mouvement et date
    list_filter = ['type_mouvement', 'date_mouvement']

    # Recherche par nom de produit ou motif
    search_fields = ['produit__nom', 'motif']

    # Tri : les plus récents en premier
    ordering = ['-date_mouvement']

    # Les mouvements ne doivent pas être modifiés (c'est un historique)
    # On met tous les champs en lecture seule
    readonly_fields = ['date_mouvement']
