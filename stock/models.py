# ============================================================
# models.py - App "stock"
# Définit les modèles : Categorie, Produit, MouvementStock
# ============================================================

from django.db import models
from django.conf import settings


class Categorie(models.Model):
    """
    Catégorie de produits. Ex: Électronique, Alimentation, Vêtements.
    Permet de regrouper les produits par famille.
    """

    # Nom de la catégorie (doit être unique pour éviter les doublons)
    nom = models.CharField(max_length=100, unique=True, verbose_name='Nom')

    # Description optionnelle de la catégorie
    description = models.TextField(blank=True, null=True, verbose_name='Description')

    # Date de création automatique
    date_creation = models.DateTimeField(auto_now_add=True, verbose_name='Date de création')

    class Meta:
        verbose_name = 'Catégorie'
        verbose_name_plural = 'Catégories'
        ordering = ['nom']

    def __str__(self):
        return self.nom


class Produit(models.Model):
    """
    Un produit est un article en stock.
    Il appartient à une catégorie et est fourni par un fournisseur.
    """

    # Nom du produit
    nom = models.CharField(max_length=200, verbose_name='Nom du produit')

    # Description du produit (optionnel)
    description = models.TextField(blank=True, null=True, verbose_name='Description')

    # Prix unitaire (en euros, avec 2 décimales : ex 12.99)
    prix = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Prix unitaire (€)'
    )

    # Quantité actuellement en stock
    quantite = models.PositiveIntegerField(default=0, verbose_name='Quantité en stock')

    # Seuil d'alerte : si quantite <= seuil_alerte, on envoie une alerte de réapprovisionnement
    seuil_alerte = models.PositiveIntegerField(
        default=5,
        verbose_name='Seuil d\'alerte',
        help_text='Alerte déclenchée quand la quantité passe sous ce seuil'
    )

    # Catégorie à laquelle appartient le produit
    # ForeignKey = relation "plusieurs produits → une catégorie"
    # on_delete=PROTECT empêche de supprimer une catégorie qui a des produits
    categorie = models.ForeignKey(
        Categorie,
        on_delete=models.PROTECT,
        related_name='produits',
        verbose_name='Catégorie'
    )

    # Fournisseur principal de ce produit
    # Import en chaîne pour éviter les imports circulaires
    fournisseur = models.ForeignKey(
        'suppliers.Fournisseur',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='produits',
        verbose_name='Fournisseur'
    )

    # Emplacement physique dans l'entrepôt (ex: "Rayon A - Étagère 3")
    emplacement = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name='Emplacement dans l\'entrepôt'
    )

    # Référence interne du produit (code article)
    reference = models.CharField(
        max_length=50,
        unique=True,
        blank=True,
        null=True,
        verbose_name='Référence'
    )

    # Image du produit (optionnel)
    image = models.ImageField(
        upload_to='images_produits/',
        blank=True,
        null=True,
        verbose_name='Image'
    )

    # Date d'ajout du produit dans le système
    date_ajout = models.DateTimeField(auto_now_add=True, verbose_name='Date d\'ajout')

    # Date de dernière modification
    date_modification = models.DateTimeField(auto_now=True, verbose_name='Dernière modification')

    class Meta:
        verbose_name = 'Produit'
        verbose_name_plural = 'Produits'
        ordering = ['nom']

    def __str__(self):
        return f"{self.nom} (stock: {self.quantite})"

    def est_en_alerte(self):
        """
        Retourne True si le stock est inférieur ou égal au seuil d'alerte.
        Cette méthode est utilisée dans les templates pour afficher une alerte visuelle.
        """
        return self.quantite <= self.seuil_alerte

    def valeur_stock(self):
        """
        Calcule la valeur totale du stock pour ce produit.
        Formule : prix × quantité
        """
        return self.prix * self.quantite


class MouvementStock(models.Model):
    """
    Enregistre chaque entrée ou sortie de stock.
    C'est l'historique des mouvements : qui a fait quoi, quand, combien.
    """

    # Type de mouvement : entrée ou sortie
    ENTREE = 'entree'
    SORTIE = 'sortie'
    AJUSTEMENT = 'ajustement'

    TYPE_MOUVEMENT = [
        (ENTREE, 'Entrée en stock'),
        (SORTIE, 'Sortie de stock'),
        (AJUSTEMENT, 'Ajustement d\'inventaire'),
    ]

    # Le produit concerné par ce mouvement
    produit = models.ForeignKey(
        Produit,
        on_delete=models.CASCADE,
        related_name='mouvements',
        verbose_name='Produit'
    )

    # Type de mouvement (entrée, sortie, ajustement)
    type_mouvement = models.CharField(
        max_length=15,
        choices=TYPE_MOUVEMENT,
        verbose_name='Type de mouvement'
    )

    # Quantité déplacée (toujours positive, le type indique le sens)
    quantite = models.PositiveIntegerField(verbose_name='Quantité')

    # Motif du mouvement (ex: "Réception commande #5", "Vente client")
    motif = models.CharField(max_length=255, blank=True, null=True, verbose_name='Motif')

    # Utilisateur qui a effectué le mouvement
    effectue_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='mouvements_effectues',
        verbose_name='Effectué par'
    )

    # Date et heure du mouvement (remplie automatiquement)
    date_mouvement = models.DateTimeField(auto_now_add=True, verbose_name='Date du mouvement')

    class Meta:
        verbose_name = 'Mouvement de stock'
        verbose_name_plural = 'Mouvements de stock'
        # Du plus récent au plus ancien
        ordering = ['-date_mouvement']

    def __str__(self):
        return f"{self.get_type_mouvement_display()} - {self.produit.nom} ({self.quantite} unités)"
