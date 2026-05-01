# ============================================================
# views.py - App "orders"
# CRUD pour : Commande
# ============================================================

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q

from .models import Commande
from .forms import FormulaireCommande, FormulaireCommandeClient
from suppliers.models import Fournisseur
from users.decorators import admin_requis, employe_requis, connexion_requise


@connexion_requise
def liste_commandes(request):
    """
    Admin/Employé : toutes les commandes.
    Client : uniquement ses propres commandes (filtrées par cree_par).
    """
    statut_filtre = request.GET.get('statut', '')
    recherche     = request.GET.get('q', '').strip()

    qs = Commande.objects.select_related('produit', 'fournisseur', 'cree_par').all()

    # Les clients ne voient que leurs propres commandes
    if request.user.est_client():
        qs = qs.filter(cree_par=request.user)

    if recherche:
        qs = qs.filter(
            Q(produit__nom__icontains=recherche) |
            Q(fournisseur__nom__icontains=recherche) |
            Q(notes__icontains=recherche)
        )
    if statut_filtre:
        qs = qs.filter(statut=statut_filtre)

    paginator = Paginator(qs, 10)
    page_obj  = paginator.get_page(request.GET.get('page', 1))

    return render(request, 'orders/liste.html', {
        'page_obj':      page_obj,
        'recherche':     recherche,
        'statut_filtre': statut_filtre,
        'statuts':       Commande.STATUT_CHOIX,
        'total':         qs.count(),
    })


@connexion_requise
def detail_commande(request, pk):
    """
    Détail d'une commande.
    Un client ne peut voir que ses propres commandes.
    """
    commande = get_object_or_404(
        Commande.objects.select_related('produit', 'fournisseur', 'cree_par'), pk=pk
    )
    # Sécurité : client ne peut pas voir la commande d'un autre client
    if request.user.est_client() and commande.cree_par != request.user:
        messages.error(request, "Vous n'avez pas accès à cette commande.")
        return redirect('liste_commandes')

    return render(request, 'orders/detail.html', {'commande': commande})


@connexion_requise
def ajouter_commande(request):
    """
    Admin/Employé : formulaire complet avec tous les champs.
    Client : formulaire simplifié (produit + quantité + notes).
             Le fournisseur est auto-rempli depuis le produit.
    """
    est_client = request.user.est_client()
    ClasseFormulaire = FormulaireCommandeClient if est_client else FormulaireCommande

    if request.method == 'POST':
        formulaire = ClasseFormulaire(request.POST)
        if formulaire.is_valid():
            commande = formulaire.save(commit=False)
            commande.cree_par = request.user

            if est_client:
                # Auto-assigner le fournisseur depuis le produit sélectionné
                produit = commande.produit
                if produit.fournisseur:
                    commande.fournisseur = produit.fournisseur
                else:
                    # Prendre le premier fournisseur disponible
                    premier = Fournisseur.objects.first()
                    if not premier:
                        messages.error(request, 'Aucun fournisseur disponible. Contactez l\'administrateur.')
                        return render(request, 'orders/form.html', {
                            'formulaire': formulaire, 'mode': 'ajout', 'titre': 'Passer une commande',
                        })
                    commande.fournisseur = premier
                commande.statut = Commande.EN_ATTENTE

            commande.save()
            messages.success(request, f'Commande #{commande.pk} créée avec succès.')
            return redirect('detail_commande', pk=commande.pk)

        messages.error(request, 'Veuillez corriger les erreurs du formulaire.')
    else:
        # Pré-remplissage depuis les paramètres GET (ex: bouton réappro de la page alertes)
        initial = {}
        if request.GET.get('produit'):
            initial['produit'] = request.GET.get('produit')
        if request.GET.get('quantite'):
            initial['quantite'] = request.GET.get('quantite')
        if not est_client and request.GET.get('fournisseur'):
            initial['fournisseur'] = request.GET.get('fournisseur')
        formulaire = ClasseFormulaire(initial=initial)

    return render(request, 'orders/form.html', {
        'formulaire': formulaire,
        'mode':        'ajout',
        'titre':       'Passer une commande' if est_client else 'Créer une commande',
        'est_client':  est_client,
    })


@employe_requis
def modifier_commande(request, pk):
    commande = get_object_or_404(Commande, pk=pk)
    if request.method == 'POST':
        formulaire = FormulaireCommande(request.POST, instance=commande)
        if formulaire.is_valid():
            formulaire.save()
            messages.success(request, f'Commande #{commande.pk} mise à jour.')
            return redirect('detail_commande', pk=pk)
        messages.error(request, 'Veuillez corriger les erreurs du formulaire.')
    else:
        formulaire = FormulaireCommande(instance=commande)

    return render(request, 'orders/form.html', {
        'formulaire': formulaire,
        'mode':  'modification',
        'titre': f'Modifier commande #{commande.pk}',
        'objet': commande,
    })


@admin_requis
def supprimer_commande(request, pk):
    commande = get_object_or_404(Commande, pk=pk)
    if request.method == 'POST':
        num = commande.pk
        commande.delete()
        messages.success(request, f'Commande #{num} supprimée.')
        return redirect('liste_commandes')
    return render(request, 'orders/supprimer.html', {'commande': commande})
