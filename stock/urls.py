# ============================================================
# urls.py - App "stock"
# URLs pour Catégories, Produits, Mouvements de stock
# ============================================================

from django.urls import path
from . import views

urlpatterns = [

    # --- Catégories ---
    path('categories/',                     views.liste_categories,    name='liste_categories'),
    path('categories/ajouter/',             views.ajouter_categorie,   name='ajouter_categorie'),
    path('categories/<int:pk>/',            views.detail_categorie,    name='detail_categorie'),
    path('categories/<int:pk>/modifier/',   views.modifier_categorie,  name='modifier_categorie'),
    path('categories/<int:pk>/supprimer/',  views.supprimer_categorie, name='supprimer_categorie'),

    # --- Produits ---
    path('produits/',                       views.liste_produits,    name='liste_produits'),
    path('produits/ajouter/',               views.ajouter_produit,   name='ajouter_produit'),
    path('produits/<int:pk>/',              views.detail_produit,    name='detail_produit'),
    path('produits/<int:pk>/modifier/',     views.modifier_produit,  name='modifier_produit'),
    path('produits/<int:pk>/supprimer/',    views.supprimer_produit, name='supprimer_produit'),

    # --- Mouvements de stock ---
    path('mouvements/',                     views.liste_mouvements,    name='liste_mouvements'),
    path('mouvements/ajouter/',             views.ajouter_mouvement,   name='ajouter_mouvement'),
    path('mouvements/<int:pk>/',            views.detail_mouvement,    name='detail_mouvement'),
    path('mouvements/<int:pk>/modifier/',   views.modifier_mouvement,  name='modifier_mouvement'),
    path('mouvements/<int:pk>/supprimer/',  views.supprimer_mouvement, name='supprimer_mouvement'),
]
