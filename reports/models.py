# ============================================================
# models.py - App "reports"
# Définit le modèle Rapport (rapports générés par les utilisateurs)
# ============================================================

from django.db import models
from django.conf import settings


class Rapport(models.Model):
    """
    Un rapport est un document généré à la demande d'un utilisateur.
    Il peut contenir des statistiques de stock, des commandes, etc.
    Il peut être exporté en PDF ou Excel.
    """

    # Types de rapports disponibles
    STOCK = 'stock'
    COMMANDES = 'commandes'
    FOURNISSEURS = 'fournisseurs'
    STATISTIQUES = 'statistiques'

    TYPE_RAPPORT = [
        (STOCK, 'Rapport de stock'),
        (COMMANDES, 'Rapport de commandes'),
        (FOURNISSEURS, 'Rapport fournisseurs'),
        (STATISTIQUES, 'Statistiques générales'),
    ]

    # Formats d'export
    PDF = 'pdf'
    EXCEL = 'excel'

    FORMAT_EXPORT = [
        (PDF, 'PDF'),
        (EXCEL, 'Excel'),
    ]

    # Titre du rapport
    titre = models.CharField(max_length=200, verbose_name='Titre du rapport')

    # Type de rapport
    type_rapport = models.CharField(
        max_length=20,
        choices=TYPE_RAPPORT,
        verbose_name='Type de rapport'
    )

    # Période couverte : date de début
    date_debut = models.DateField(blank=True, null=True, verbose_name='Date de début')

    # Période couverte : date de fin
    date_fin = models.DateField(blank=True, null=True, verbose_name='Date de fin')

    # Format d'export choisi par l'utilisateur
    format_export = models.CharField(
        max_length=5,
        choices=FORMAT_EXPORT,
        default=PDF,
        verbose_name='Format d\'export'
    )

    # Fichier généré (chemin vers le PDF ou Excel)
    fichier = models.FileField(
        upload_to='rapports/',
        blank=True,
        null=True,
        verbose_name='Fichier généré'
    )

    # Utilisateur qui a demandé ce rapport
    genere_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Généré par'
    )

    # Date de génération (automatique)
    date_generation = models.DateTimeField(auto_now_add=True, verbose_name='Date de génération')

    class Meta:
        verbose_name = 'Rapport'
        verbose_name_plural = 'Rapports'
        ordering = ['-date_generation']

    def __str__(self):
        return f"{self.titre} ({self.get_type_rapport_display()}) - {self.date_generation.strftime('%d/%m/%Y')}"
