# ============================================================
# admin.py - App "reports"
# Configuration de l'admin pour les Rapports
# ============================================================

from django.contrib import admin
from .models import Rapport


@admin.register(Rapport)
class RapportAdmin(admin.ModelAdmin):

    # Colonnes dans la liste des rapports
    list_display = ['titre', 'type_rapport', 'format_export', 'date_debut', 'date_fin', 'genere_par', 'date_generation']

    # Filtres par type de rapport et format
    list_filter = ['type_rapport', 'format_export', 'date_generation']

    # Recherche par titre
    search_fields = ['titre']

    # Ces champs sont remplis automatiquement
    readonly_fields = ['date_generation', 'genere_par']

    # Pré-remplir "genere_par" avec l'utilisateur connecté
    def save_model(self, request, obj, form, change):
        if not change:
            obj.genere_par = request.user
        super().save_model(request, obj, form, change)
