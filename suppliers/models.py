# ============================================================
# models.py - App "suppliers"
# Définit le modèle Fournisseur
# ============================================================

from django.db import models


class Fournisseur(models.Model):
    """
    Un fournisseur est une entreprise qui nous livre des produits.
    """

    # Nom commercial du fournisseur
    nom = models.CharField(max_length=200, verbose_name='Nom du fournisseur')

    # Numéro de téléphone de contact
    telephone = models.CharField(max_length=20, verbose_name='Téléphone')

    # Email de contact
    email = models.EmailField(verbose_name='Email')

    # Adresse postale complète
    adresse = models.TextField(verbose_name='Adresse')

    # Délai moyen de livraison en jours (ex: 5 = livraison en 5 jours)
    delai_livraison = models.PositiveIntegerField(
        default=7,
        verbose_name='Délai de livraison (jours)',
        help_text='Nombre de jours moyen pour recevoir une commande'
    )

    # Personne à contacter chez ce fournisseur
    contact_nom = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name='Nom du contact'
    )

    # Date à laquelle on a ajouté ce fournisseur dans le système
    date_ajout = models.DateTimeField(auto_now_add=True, verbose_name='Date d\'ajout')

    class Meta:
        verbose_name = 'Fournisseur'
        verbose_name_plural = 'Fournisseurs'
        # Trier les fournisseurs par nom par défaut
        ordering = ['nom']

    def __str__(self):
        return f"{self.nom} (livraison : {self.delai_livraison}j)"
