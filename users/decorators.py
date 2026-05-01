# ============================================================
# decorators.py - App "users"
# Décorateurs de permissions par rôle pour G-Stocks
#
# Un décorateur Django fonctionne comme un "gardien" :
# il enveloppe une vue et vérifie les droits AVANT d'exécuter la vue.
#
# Utilisation :
#   @admin_requis
#   def ma_vue(request):
#       ...
# ============================================================

from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


# ============================================================
# Décorateur : ADMIN uniquement
# ============================================================

def admin_requis(vue_func):
    """
    Protège une vue : seul un utilisateur avec le rôle 'admin' peut y accéder.
    Tous les autres (employés, clients, visiteurs) sont redirigés.
    """
    @wraps(vue_func)  # Préserve le nom et la docstring de la vue originale
    def wrapper(request, *args, **kwargs):

        # Étape 1 : vérifier que l'utilisateur est connecté
        if not request.user.is_authenticated:
            messages.error(
                request,
                'Vous devez être connecté pour accéder à cette page.'
            )
            return redirect('login')

        # Étape 2 : vérifier que c'est bien un admin
        if not request.user.est_admin():
            messages.error(
                request,
                "Accès refusé : vous n'avez pas les droits administrateur."
            )
            return redirect('acces_refuse')

        # Tout est bon : on exécute la vue
        return vue_func(request, *args, **kwargs)

    return wrapper


# ============================================================
# Décorateur : EMPLOYÉ ou ADMIN
# ============================================================

def employe_requis(vue_func):
    """
    Protège une vue : les admins ET les employés peuvent accéder.
    Les clients et visiteurs sont refusés.
    """
    @wraps(vue_func)
    def wrapper(request, *args, **kwargs):

        if not request.user.is_authenticated:
            messages.error(
                request,
                'Vous devez être connecté pour accéder à cette page.'
            )
            return redirect('login')

        # Admin OU employé sont autorisés
        if not (request.user.est_admin() or request.user.est_employe()):
            messages.error(
                request,
                'Accès refusé : cette section est réservée au personnel.'
            )
            return redirect('acces_refuse')

        return vue_func(request, *args, **kwargs)

    return wrapper


# ============================================================
# Décorateur : CLIENT ou ADMIN
# ============================================================

def client_requis(vue_func):
    """
    Protège une vue : les admins ET les clients peuvent accéder.
    (Utile pour les pages client que l'admin peut aussi consulter.)
    Les employés sans droit client sont refusés.
    """
    @wraps(vue_func)
    def wrapper(request, *args, **kwargs):

        if not request.user.is_authenticated:
            messages.error(
                request,
                'Vous devez être connecté pour accéder à cette page.'
            )
            return redirect('login')

        # Admin OU client sont autorisés
        if not (request.user.est_admin() or request.user.est_client()):
            messages.error(
                request,
                'Accès refusé : cette section est réservée aux clients.'
            )
            return redirect('acces_refuse')

        return vue_func(request, *args, **kwargs)

    return wrapper


# ============================================================
# Décorateur : CONNECTÉ (peu importe le rôle)
# ============================================================

def connexion_requise(vue_func):
    """
    Vérifie seulement que l'utilisateur est connecté, quel que soit son rôle.
    Alternative francophone à @login_required de Django.
    """
    @wraps(vue_func)
    def wrapper(request, *args, **kwargs):

        if not request.user.is_authenticated:
            messages.error(
                request,
                'Vous devez être connecté pour accéder à cette page.'
            )
            return redirect('login')

        return vue_func(request, *args, **kwargs)

    return wrapper
