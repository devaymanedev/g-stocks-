# ============================================================
# context_processors.py - App "stock"
# Injecte des variables globales dans TOUS les templates.
#
# Un context processor = une fonction qui reçoit la requête
# et retourne un dictionnaire ajouté automatiquement au contexte
# de chaque template rendu par Django.
# ============================================================

from django.db.models import F
from stock.models import Produit


def nb_alertes_context(request):
    """
    Calcule le nombre de produits dont le stock est inférieur
    ou égal au seuil d'alerte, et l'injecte dans tous les templates.

    Utilisation dans les templates : {{ nb_alertes }}

    F('seuil_alerte') = référence au champ de la même ligne en base de données.
    C'est plus efficace qu'une boucle Python car le calcul se fait en SQL.
    """
    # Utilisateurs non connectés : pas d'alerte à afficher
    if not request.user.is_authenticated:
        return {'nb_alertes': 0}

    try:
        # quantite__lte = quantite Less Than or Equal to (inférieur ou égal)
        # F('seuil_alerte') permet de comparer deux colonnes de la même ligne
        count = Produit.objects.filter(quantite__lte=F('seuil_alerte')).count()
    except Exception:
        # En cas d'erreur (ex: migration pas encore appliquée), on retourne 0
        count = 0

    return {'nb_alertes': count}
