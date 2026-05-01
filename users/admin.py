# ============================================================
# admin.py - App "users"
# Configuration de l'interface d'administration Django pour les utilisateurs
# ============================================================

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Utilisateur


# On étend UserAdmin (la classe admin de base de Django pour les utilisateurs)
# pour y ajouter nos champs personnalisés (role, telephone, adresse, etc.)
@admin.register(Utilisateur)
class UtilisateurAdmin(UserAdmin):

    # Colonnes affichées dans la liste des utilisateurs
    list_display = ['username', 'first_name', 'last_name', 'email', 'role', 'is_active', 'date_joined']

    # Filtres dans la colonne de droite
    list_filter = ['role', 'is_active', 'is_staff']

    # Champs sur lesquels on peut faire une recherche
    search_fields = ['username', 'first_name', 'last_name', 'email']

    # Tri par défaut : les plus récents en premier
    ordering = ['-date_joined']

    # On ajoute nos champs personnalisés dans les sections du formulaire d'édition
    # fieldsets définit l'organisation des champs dans la page de modification
    fieldsets = UserAdmin.fieldsets + (
        ('Informations G-Stocks', {
            'fields': ('role', 'telephone', 'adresse', 'date_naissance', 'photo'),
        }),
    )

    # Champs affichés lors de la création d'un nouvel utilisateur
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Informations G-Stocks', {
            'fields': ('role', 'telephone'),
        }),
    )
