# ============================================================
# views.py - App "users"
# Vues pour l'authentification et les dashboards de G-Stocks
#
# Une vue Django = une fonction qui reçoit une requête HTTP
# et retourne une réponse HTTP (page HTML, redirection, etc.)
# ============================================================

import json
from datetime import timedelta

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.utils import timezone
from django.db.models import Sum, Count, F, ExpressionWrapper, DecimalField
from django.db.models.functions import TruncDate

from .forms import FormulaireConnexion, FormulaireInscription
from .decorators import admin_requis, employe_requis, client_requis


# ============================================================
# PAGE D'ACCUEIL  GET /
# ============================================================

def accueil(request):
    """
    Page d'accueil de G-Stocks.
    - Utilisateur connecté  → redirige vers son dashboard selon son rôle
    - Utilisateur non connecté → affiche la page de bienvenue
    """
    if request.user.is_authenticated:
        return _rediriger_selon_role(request.user)
    return render(request, 'home.html')


# ============================================================
# CONNEXION  GET/POST /login/
# ============================================================

def connexion(request):
    """
    GET  → affiche le formulaire de connexion vide
    POST → traite les identifiants et connecte l'utilisateur

    authenticate() vérifie username/password en base de données.
    login() crée la session Django (cookie de session).
    """
    if request.user.is_authenticated:
        return _rediriger_selon_role(request.user)

    if request.method == 'POST':
        formulaire = FormulaireConnexion(request.POST)

        if formulaire.is_valid():
            nom_utilisateur = formulaire.cleaned_data['nom_utilisateur']
            mot_de_passe    = formulaire.cleaned_data['mot_de_passe']

            utilisateur = authenticate(
                request,
                username=nom_utilisateur,
                password=mot_de_passe,
            )

            if utilisateur is not None:
                if not utilisateur.is_active:
                    messages.error(
                        request,
                        "Votre compte a été désactivé. "
                        "Contactez l'administrateur pour le réactiver."
                    )
                    return render(request, 'users/login.html', {'formulaire': formulaire})

                login(request, utilisateur)
                prenom_ou_username = utilisateur.get_full_name() or utilisateur.username
                messages.success(
                    request,
                    f"Bienvenue, {prenom_ou_username} ! "
                    f"Connecté en tant que : {utilisateur.get_role_display()}."
                )
                return _rediriger_selon_role(utilisateur)

            else:
                messages.error(
                    request,
                    "Nom d'utilisateur ou mot de passe incorrect. Veuillez réessayer."
                )

    else:
        formulaire = FormulaireConnexion()

    return render(request, 'users/login.html', {'formulaire': formulaire})


# ============================================================
# DÉCONNEXION  POST /logout/
# ============================================================

def deconnexion(request):
    """
    Déconnecte l'utilisateur (supprime sa session).
    Redirige toujours vers la page de connexion.
    """
    logout(request)
    messages.success(request, 'Vous avez été déconnecté. À bientôt !')
    return redirect('login')


# ============================================================
# INSCRIPTION  GET/POST /register/
# ============================================================

def inscription(request):
    """
    Inscription réservée aux nouveaux clients.
    Le rôle 'client' est forcé dans FormulaireInscription.save().
    """
    if request.user.is_authenticated:
        return _rediriger_selon_role(request.user)

    if request.method == 'POST':
        formulaire = FormulaireInscription(request.POST)
        if formulaire.is_valid():
            formulaire.save()
            messages.success(
                request,
                'Compte créé avec succès ! '
                'Vous pouvez maintenant vous connecter avec vos identifiants.'
            )
            return redirect('login')
        else:
            messages.error(
                request,
                'Veuillez corriger les erreurs indiquées dans le formulaire.'
            )
    else:
        formulaire = FormulaireInscription()

    return render(request, 'users/register.html', {'formulaire': formulaire})


# ============================================================
# ACCÈS REFUSÉ  /acces-refuse/
# ============================================================

def acces_refuse(request):
    """Page 403 : accès non autorisé pour ce rôle."""
    return render(request, 'users/403.html', status=403)


# ============================================================
# DASHBOARD ADMIN  /dashboard/admin/
# ============================================================

@admin_requis
def dashboard_admin(request):
    """
    Tableau de bord administrateur avec :
    - 4 KPI cards : produits, alertes, valeur stock, commandes en cours
    - 2 graphiques Chart.js : catégories (anneau) + mouvements 30j (barres)
    - 2 tableaux compacts : derniers mouvements + produits en alerte
    """
    from stock.models import Produit, MouvementStock, Categorie
    from orders.models import Commande

    maintenant       = timezone.now()
    il_y_a_30_jours  = maintenant - timedelta(days=30)

    # ---- KPIs ----

    total_produits = Produit.objects.count()

    nb_produits_alerte = Produit.objects.filter(quantite__lte=F('seuil_alerte')).count()

    # ExpressionWrapper permet de faire prix × quantite en SQL (pas en Python)
    valeur_stock = Produit.objects.aggregate(
        total=Sum(
            ExpressionWrapper(F('prix') * F('quantite'), output_field=DecimalField())
        )
    )['total'] or 0

    # Commandes non terminées (ni livrées ni annulées)
    commandes_en_cours = Commande.objects.exclude(
        statut__in=[Commande.LIVREE, Commande.ANNULEE]
    ).count()

    # ---- Données Chart.js : catégories (graphique en anneau) ----
    cats = (
        Categorie.objects
        .annotate(nb=Count('produits'))
        .values('nom', 'nb')
        .order_by('-nb')
    )
    categories_labels = json.dumps([c['nom'] for c in cats])
    categories_data   = json.dumps([c['nb']  for c in cats])

    # ---- Données Chart.js : mouvements sur 30 jours (graphique en barres) ----
    # TruncDate groupe les enregistrements par date (jour sans l'heure)
    mouvs_par_jour = (
        MouvementStock.objects
        .filter(date_mouvement__gte=il_y_a_30_jours)
        .annotate(jour=TruncDate('date_mouvement'))
        .values('jour')
        .annotate(nb=Count('id'))
        .order_by('jour')
    )
    mouvs_labels = json.dumps([str(m['jour']) for m in mouvs_par_jour])
    mouvs_data   = json.dumps([m['nb']        for m in mouvs_par_jour])

    # ---- Tables compactes ----

    # 5 derniers mouvements
    derniers_mouvements = (
        MouvementStock.objects
        .select_related('produit', 'effectue_par')
        .order_by('-date_mouvement')[:5]
    )

    # Produits en alerte (jusqu'à 5 pour le tableau compact)
    produits_alerte = (
        Produit.objects
        .filter(quantite__lte=F('seuil_alerte'))
        .select_related('categorie', 'fournisseur')
        .order_by('quantite')[:5]
    )

    return render(request, 'dashboards/admin.html', {
        'total_produits':       total_produits,
        'nb_produits_alerte':   nb_produits_alerte,
        'valeur_stock':         valeur_stock,
        'commandes_en_cours':   commandes_en_cours,
        'categories_labels':    categories_labels,
        'categories_data':      categories_data,
        'mouvs_labels':         mouvs_labels,
        'mouvs_data':           mouvs_data,
        'derniers_mouvements':  derniers_mouvements,
        'produits_alerte':      produits_alerte,
    })


# ============================================================
# DASHBOARD EMPLOYÉ  /dashboard/employe/
# ============================================================

@employe_requis
def dashboard_employe(request):
    """
    Tableau de bord employé avec :
    - Stats du jour (mouvements aujourd'hui)
    - Commandes en attente
    - Produits en alerte
    """
    from stock.models import Produit, MouvementStock
    from orders.models import Commande

    aujourd_hui = timezone.now().date()

    # Mouvements enregistrés aujourd'hui
    mouvements_aujourd_hui = MouvementStock.objects.filter(
        date_mouvement__date=aujourd_hui
    ).count()

    # Commandes en attente de traitement
    commandes_en_attente = Commande.objects.filter(statut=Commande.EN_ATTENTE).count()

    # Produits sous le seuil d'alerte
    nb_produits_alerte = Produit.objects.filter(quantite__lte=F('seuil_alerte')).count()
    produits_alerte    = (
        Produit.objects
        .filter(quantite__lte=F('seuil_alerte'))
        .select_related('categorie', 'fournisseur')
        .order_by('quantite')[:5]
    )

    # Commandes récentes en attente
    commandes_recentes = (
        Commande.objects
        .filter(statut=Commande.EN_ATTENTE)
        .select_related('produit', 'fournisseur')
        .order_by('-date_commande')[:5]
    )

    return render(request, 'dashboards/employe.html', {
        'mouvements_aujourd_hui': mouvements_aujourd_hui,
        'commandes_en_attente':   commandes_en_attente,
        'nb_produits_alerte':     nb_produits_alerte,
        'produits_alerte':        produits_alerte,
        'commandes_recentes':     commandes_recentes,
    })


# ============================================================
# DASHBOARD CLIENT  /dashboard/client/
# ============================================================

@client_requis
def dashboard_client(request):
    """
    Espace personnel du client avec :
    - Nombre de commandes total et en cours
    - Liste des 5 dernières commandes
    """
    from orders.models import Commande

    # Toutes les commandes du client connecté
    mes_commandes = (
        Commande.objects
        .filter(cree_par=request.user)
        .select_related('produit', 'fournisseur')
        .order_by('-date_commande')
    )

    # Commandes encore actives (non livrées ni annulées)
    commandes_en_cours = mes_commandes.exclude(
        statut__in=[Commande.LIVREE, Commande.ANNULEE]
    )

    return render(request, 'dashboards/client.html', {
        'mes_commandes':          mes_commandes[:5],
        'nb_commandes_total':     mes_commandes.count(),
        'nb_commandes_en_cours':  commandes_en_cours.count(),
    })


# ============================================================
# FONCTION UTILITAIRE INTERNE
# ============================================================

def _rediriger_selon_role(utilisateur):
    """
    Retourne une réponse de redirection selon le rôle de l'utilisateur.
    Préfixe _ = fonction interne, pas exposée comme URL.
    """
    if utilisateur.est_admin():
        return redirect('dashboard_admin')
    elif utilisateur.est_employe():
        return redirect('dashboard_employe')
    else:
        return redirect('dashboard_client')
