# ============================================================
# urls.py - App "users"
# Définition des URLs pour l'authentification et les dashboards
#
# Django compare l'URL reçue à chaque path() de bas en haut
# et exécute la vue correspondante à la première correspondance.
# ============================================================

from django.urls import path

# On importe toutes les vues du fichier views.py
from . import views

urlpatterns = [

    # ----------------------------------------------------------
    # Page d'accueil
    # URL : /
    # ----------------------------------------------------------
    path('', views.accueil, name='accueil'),

    # ----------------------------------------------------------
    # Authentification
    # ----------------------------------------------------------

    # URL : /login/
    # GET  → affiche le formulaire de connexion
    # POST → traite les identifiants
    path('login/', views.connexion, name='login'),

    # URL : /logout/
    # Déconnecte l'utilisateur et redirige vers /login/
    path('logout/', views.deconnexion, name='logout'),

    # URL : /register/
    # GET  → affiche le formulaire d'inscription (clients uniquement)
    # POST → crée le compte
    path('register/', views.inscription, name='register'),

    # ----------------------------------------------------------
    # Page d'accès refusé (403)
    # ----------------------------------------------------------
    path('acces-refuse/', views.acces_refuse, name='acces_refuse'),

    # ----------------------------------------------------------
    # Dashboards par rôle
    # ----------------------------------------------------------

    # URL : /dashboard/admin/   → réservé aux admins
    path('dashboard/admin/', views.dashboard_admin, name='dashboard_admin'),

    # URL : /dashboard/employe/ → réservé aux employés (et admins)
    path('dashboard/employe/', views.dashboard_employe, name='dashboard_employe'),

    # URL : /dashboard/client/  → réservé aux clients (et admins)
    path('dashboard/client/', views.dashboard_client, name='dashboard_client'),
]
