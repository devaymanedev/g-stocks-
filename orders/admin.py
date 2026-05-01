# ============================================================
# admin.py - App "orders"
# Configuration de l'admin pour les Commandes
# ============================================================

from django.contrib import admin
from .models import Commande


@admin.register(Commande)
class CommandeAdmin(admin.ModelAdmin):

    # Colonnes dans la liste des commandes
    list_display = ['id', 'produit', 'fournisseur', 'quantite', 'statut', 'date_commande', 'date_livraison_prevue', 'cree_par']

    # Filtres par statut et date
    list_filter = ['statut', 'date_commande']

    # Recherche par nom de produit ou fournisseur
    search_fields = ['produit__nom', 'fournisseur__nom']

    # Permet de changer le statut directement dans la liste
    list_editable = ['statut']

    # Organisation des champs dans le formulaire
    fieldsets = (
        ('Détails de la commande', {
            'fields': ('produit', 'fournisseur', 'quantite', 'prix_unitaire')
        }),
        ('Suivi', {
            'fields': ('statut', 'date_livraison_prevue', 'date_livraison_reelle', 'notes')
        }),
    )

    # Ces champs sont remplis automatiquement, on ne peut pas les modifier
    readonly_fields = ['date_commande', 'cree_par']

    # Pré-remplir "cree_par" avec l'utilisateur connecté à l'admin
    def save_model(self, request, obj, form, change):
        # Si c'est une nouvelle commande (pas une modification), on enregistre qui l'a créée
        if not change:
            obj.cree_par = request.user
        super().save_model(request, obj, form, change)
