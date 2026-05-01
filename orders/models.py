# ============================================================
# models.py - App "orders"
# Définit le modèle Commande (commandes passées aux fournisseurs)
# ============================================================

from django.db import models
from django.conf import settings


class Commande(models.Model):
    """
    Une commande représente un bon de commande passé à un fournisseur.
    Elle concerne un produit spécifique dont on veut réapprovisionner le stock.
    """

    # Statuts possibles d'une commande (cycle de vie)
    EN_ATTENTE = 'en_attente'
    CONFIRMEE = 'confirmee'
    EXPEDIEE = 'expediee'
    LIVREE = 'livree'
    ANNULEE = 'annulee'

    STATUT_CHOIX = [
        (EN_ATTENTE, 'En attente'),
        (CONFIRMEE, 'Confirmée'),
        (EXPEDIEE, 'Expédiée'),
        (LIVREE, 'Livrée'),
        (ANNULEE, 'Annulée'),
    ]

    # Le produit commandé
    produit = models.ForeignKey(
        'stock.Produit',
        on_delete=models.PROTECT,
        related_name='commandes',
        verbose_name='Produit'
    )

    # Le fournisseur à qui on passe la commande
    fournisseur = models.ForeignKey(
        'suppliers.Fournisseur',
        on_delete=models.PROTECT,
        related_name='commandes',
        verbose_name='Fournisseur'
    )

    # Quantité commandée
    quantite = models.PositiveIntegerField(verbose_name='Quantité commandée')

    # Statut actuel de la commande
    statut = models.CharField(
        max_length=15,
        choices=STATUT_CHOIX,
        default=EN_ATTENTE,
        verbose_name='Statut'
    )

    # Date à laquelle la commande a été passée (automatique à la création)
    date_commande = models.DateTimeField(auto_now_add=True, verbose_name='Date de commande')

    # Date de livraison prévue (calculée à partir du délai fournisseur ou saisie manuellement)
    date_livraison_prevue = models.DateField(
        blank=True,
        null=True,
        verbose_name='Date de livraison prévue'
    )

    # Date de livraison réelle (remplie quand la commande est reçue)
    date_livraison_reelle = models.DateField(
        blank=True,
        null=True,
        verbose_name='Date de livraison réelle'
    )

    # Prix unitaire négocié pour cette commande
    prix_unitaire = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name='Prix unitaire (€)'
    )

    # Notes ou commentaires sur la commande
    notes = models.TextField(blank=True, null=True, verbose_name='Notes')

    # Utilisateur qui a créé cette commande
    cree_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='commandes_creees',
        verbose_name='Créé par'
    )

    class Meta:
        verbose_name = 'Commande'
        verbose_name_plural = 'Commandes'
        # Les commandes les plus récentes en premier
        ordering = ['-date_commande']

    def __str__(self):
        return f"Commande #{self.pk} - {self.produit.nom} x{self.quantite} ({self.get_statut_display()})"

    def montant_total(self):
        """Calcule le montant total de la commande."""
        if self.prix_unitaire:
            return self.prix_unitaire * self.quantite
        return None

    def est_en_retard(self):
        """Retourne True si la livraison prévue est dépassée et la commande pas encore livrée."""
        from django.utils import timezone
        if self.date_livraison_prevue and self.statut not in [self.LIVREE, self.ANNULEE]:
            return timezone.now().date() > self.date_livraison_prevue
        return False
