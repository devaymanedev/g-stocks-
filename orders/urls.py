# ============================================================
# urls.py - App "orders"
# URLs pour Commandes
# ============================================================

from django.urls import path
from . import views

urlpatterns = [
    path('commandes/',                    views.liste_commandes,    name='liste_commandes'),
    path('commandes/ajouter/',            views.ajouter_commande,   name='ajouter_commande'),
    path('commandes/<int:pk>/',           views.detail_commande,    name='detail_commande'),
    path('commandes/<int:pk>/modifier/',  views.modifier_commande,  name='modifier_commande'),
    path('commandes/<int:pk>/supprimer/', views.supprimer_commande, name='supprimer_commande'),
]
