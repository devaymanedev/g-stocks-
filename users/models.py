# ============================================================
# models.py - App "users"
# Définit le modèle Utilisateur personnalisé de G-Stocks
# ============================================================

from django.contrib.auth.models import AbstractUser
from django.db import models


# On crée notre propre modèle Utilisateur en héritant de AbstractUser.
# AbstractUser contient déjà : username, password, email, first_name, last_name.
# On ajoute juste le champ "role" pour gérer les permissions.
class Utilisateur(AbstractUser):

    # Les 3 rôles possibles dans l'application
    ROLE_ADMIN = 'admin'
    ROLE_EMPLOYE = 'employe'
    ROLE_CLIENT = 'client'

    # Liste des choix affichés dans l'admin et les formulaires
    CHOIX_ROLE = [
        (ROLE_ADMIN, 'Administrateur'),
        (ROLE_EMPLOYE, 'Employé'),
        (ROLE_CLIENT, 'Client'),
    ]

    # Champ rôle : par défaut, tout nouvel utilisateur est "client"
    role = models.CharField(
        max_length=10,
        choices=CHOIX_ROLE,
        default=ROLE_CLIENT,
        verbose_name='Rôle',
    )

    # Numéro de téléphone (optionnel)
    telephone = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        verbose_name='Téléphone',
    )

    # Adresse physique (optionnel)
    adresse = models.TextField(
        blank=True,
        null=True,
        verbose_name='Adresse',
    )

    # Date de naissance (optionnel)
    date_naissance = models.DateField(
        blank=True,
        null=True,
        verbose_name='Date de naissance',
    )

    # Photo de profil (optionnel, stockée dans le dossier media/photos_profil/)
    photo = models.ImageField(
        upload_to='photos_profil/',
        blank=True,
        null=True,
        verbose_name='Photo de profil',
    )

    class Meta:
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'

    # Méthode pratique pour vérifier si l'utilisateur est admin
    def est_admin(self):
        return self.role == self.ROLE_ADMIN

    # Méthode pratique pour vérifier si l'utilisateur est employé
    def est_employe(self):
        return self.role == self.ROLE_EMPLOYE

    # Méthode pratique pour vérifier si l'utilisateur est client
    def est_client(self):
        return self.role == self.ROLE_CLIENT

    def __str__(self):
        # Affiche "Prénom Nom (rôle)" dans l'admin
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"
