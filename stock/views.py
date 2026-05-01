# ============================================================
# views.py - App "stock"
# CRUD pour : Catégorie, Produit, MouvementStock
# ============================================================

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, F

from .models import Categorie, Produit, MouvementStock
from .forms import FormulaireCategorie, FormulaireProduit, FormulaireMouvement
from users.decorators import admin_requis, employe_requis, connexion_requise


# ============================================================
# ░░ CATÉGORIES ░░
# ============================================================

@employe_requis
def liste_categories(request):
    """Liste toutes les catégories avec recherche et pagination."""
    recherche = request.GET.get('q', '').strip()
    qs = Categorie.objects.all()

    if recherche:
        qs = qs.filter(Q(nom__icontains=recherche) | Q(description__icontains=recherche))

    paginator = Paginator(qs, 10)
    page_obj  = paginator.get_page(request.GET.get('page', 1))

    return render(request, 'stock/categories/liste.html', {
        'page_obj':  page_obj,
        'recherche': recherche,
        'total':     qs.count(),
    })


@employe_requis
def detail_categorie(request, pk):
    categorie = get_object_or_404(Categorie, pk=pk)
    produits  = categorie.produits.all()
    return render(request, 'stock/categories/detail.html', {
        'categorie': categorie,
        'produits':  produits,
    })


@employe_requis
def ajouter_categorie(request):
    if request.method == 'POST':
        formulaire = FormulaireCategorie(request.POST)
        if formulaire.is_valid():
            cat = formulaire.save()
            messages.success(request, f'Catégorie « {cat.nom} » créée avec succès.')
            return redirect('liste_categories')
        messages.error(request, 'Veuillez corriger les erreurs du formulaire.')
    else:
        formulaire = FormulaireCategorie()

    return render(request, 'stock/categories/form.html', {
        'formulaire': formulaire,
        'mode':  'ajout',
        'titre': 'Ajouter une catégorie',
    })


@employe_requis
def modifier_categorie(request, pk):
    categorie = get_object_or_404(Categorie, pk=pk)
    if request.method == 'POST':
        formulaire = FormulaireCategorie(request.POST, instance=categorie)
        if formulaire.is_valid():
            formulaire.save()
            messages.success(request, f'Catégorie « {categorie.nom} » modifiée.')
            return redirect('liste_categories')
        messages.error(request, 'Veuillez corriger les erreurs du formulaire.')
    else:
        formulaire = FormulaireCategorie(instance=categorie)

    return render(request, 'stock/categories/form.html', {
        'formulaire': formulaire,
        'mode':  'modification',
        'titre': f'Modifier : {categorie.nom}',
        'objet': categorie,
    })


@admin_requis
def supprimer_categorie(request, pk):
    categorie = get_object_or_404(Categorie, pk=pk)
    if request.method == 'POST':
        nom = categorie.nom
        try:
            categorie.delete()
            messages.success(request, f'Catégorie « {nom} » supprimée.')
            return redirect('liste_categories')
        except Exception:
            messages.error(request, f'Impossible de supprimer « {nom} » : des produits y sont associés.')
            return redirect('detail_categorie', pk=pk)
    return render(request, 'stock/categories/supprimer.html', {'categorie': categorie})


# ============================================================
# ░░ PRODUITS ░░
# ============================================================

@connexion_requise
def liste_produits(request):
    """Liste tous les produits — clients inclus (lecture seule)."""
    recherche        = request.GET.get('q', '').strip()
    categorie_filtre = request.GET.get('categorie', '')
    alerte_filtre    = request.GET.get('alerte', '')

    qs = Produit.objects.select_related('categorie', 'fournisseur').all()

    if recherche:
        qs = qs.filter(
            Q(nom__icontains=recherche) |
            Q(description__icontains=recherche) |
            Q(reference__icontains=recherche)
        )
    if categorie_filtre:
        qs = qs.filter(categorie_id=categorie_filtre)
    if alerte_filtre == '1':
        # F() compare deux champs du même objet sans charger en Python
        qs = qs.filter(quantite__lte=F('seuil_alerte'))

    paginator = Paginator(qs, 10)
    page_obj  = paginator.get_page(request.GET.get('page', 1))

    return render(request, 'stock/produits/liste.html', {
        'page_obj':        page_obj,
        'recherche':       recherche,
        'categories':      Categorie.objects.all(),
        'categorie_filtre': categorie_filtre,
        'alerte_filtre':   alerte_filtre,
        'total':           qs.count(),
    })


@connexion_requise
def detail_produit(request, pk):
    produit    = get_object_or_404(
        Produit.objects.select_related('categorie', 'fournisseur'), pk=pk
    )
    mouvements = produit.mouvements.select_related('effectue_par').all()[:10]
    return render(request, 'stock/produits/detail.html', {
        'produit':    produit,
        'mouvements': mouvements,
    })


@employe_requis
def ajouter_produit(request):
    if request.method == 'POST':
        formulaire = FormulaireProduit(request.POST)
        if formulaire.is_valid():
            produit = formulaire.save()
            messages.success(request, f'Produit « {produit.nom} » ajouté au catalogue.')
            return redirect('liste_produits')
        messages.error(request, 'Veuillez corriger les erreurs du formulaire.')
    else:
        formulaire = FormulaireProduit()

    return render(request, 'stock/produits/form.html', {
        'formulaire': formulaire,
        'mode':  'ajout',
        'titre': 'Ajouter un produit',
    })


@employe_requis
def modifier_produit(request, pk):
    produit = get_object_or_404(Produit, pk=pk)
    if request.method == 'POST':
        formulaire = FormulaireProduit(request.POST, instance=produit)
        if formulaire.is_valid():
            formulaire.save()
            messages.success(request, f'Produit « {produit.nom} » mis à jour.')
            return redirect('detail_produit', pk=pk)
        messages.error(request, 'Veuillez corriger les erreurs du formulaire.')
    else:
        formulaire = FormulaireProduit(instance=produit)

    return render(request, 'stock/produits/form.html', {
        'formulaire': formulaire,
        'mode':  'modification',
        'titre': f'Modifier : {produit.nom}',
        'objet': produit,
    })


@admin_requis
def supprimer_produit(request, pk):
    produit = get_object_or_404(Produit, pk=pk)
    if request.method == 'POST':
        nom = produit.nom
        produit.delete()
        messages.success(request, f'Produit « {nom} » supprimé.')
        return redirect('liste_produits')
    return render(request, 'stock/produits/supprimer.html', {'produit': produit})


# ============================================================
# ░░ MOUVEMENTS DE STOCK ░░
# ============================================================

@employe_requis
def liste_mouvements(request):
    recherche      = request.GET.get('q', '').strip()
    type_filtre    = request.GET.get('type', '')
    produit_filtre = request.GET.get('produit', '')

    qs = MouvementStock.objects.select_related('produit', 'effectue_par').all()

    if recherche:
        qs = qs.filter(
            Q(produit__nom__icontains=recherche) | Q(motif__icontains=recherche)
        )
    if type_filtre:
        qs = qs.filter(type_mouvement=type_filtre)
    if produit_filtre:
        qs = qs.filter(produit_id=produit_filtre)

    paginator = Paginator(qs, 10)
    page_obj  = paginator.get_page(request.GET.get('page', 1))

    return render(request, 'stock/mouvements/liste.html', {
        'page_obj':       page_obj,
        'recherche':      recherche,
        'type_filtre':    type_filtre,
        'produit_filtre': produit_filtre,
        'produits':       Produit.objects.order_by('nom'),
        'types':          MouvementStock.TYPE_MOUVEMENT,
        'total':          qs.count(),
    })


@employe_requis
def detail_mouvement(request, pk):
    mouvement = get_object_or_404(
        MouvementStock.objects.select_related('produit', 'effectue_par'), pk=pk
    )
    return render(request, 'stock/mouvements/detail.html', {'mouvement': mouvement})


@employe_requis
def ajouter_mouvement(request):
    """
    Crée un mouvement ET met à jour la quantité du produit.
      - entrée    : produit.quantite += qte
      - sortie    : produit.quantite -= qte  (vérifie stock suffisant)
      - ajustement: produit.quantite  = qte
    """
    if request.method == 'POST':
        formulaire = FormulaireMouvement(request.POST)
        if formulaire.is_valid():
            mouvement = formulaire.save(commit=False)
            mouvement.effectue_par = request.user
            produit = mouvement.produit
            qte     = mouvement.quantite

            if mouvement.type_mouvement == MouvementStock.ENTREE:
                produit.quantite += qte

            elif mouvement.type_mouvement == MouvementStock.SORTIE:
                if produit.quantite < qte:
                    messages.error(
                        request,
                        f'Stock insuffisant pour « {produit.nom} » '
                        f'(disponible : {produit.quantite}, demandé : {qte}).'
                    )
                    return render(request, 'stock/mouvements/form.html', {
                        'formulaire': formulaire, 'mode': 'ajout',
                        'titre': 'Enregistrer un mouvement',
                    })
                produit.quantite -= qte

            elif mouvement.type_mouvement == MouvementStock.AJUSTEMENT:
                produit.quantite = qte

            produit.save()
            mouvement.save()
            messages.success(
                request,
                f'{mouvement.get_type_mouvement_display()} enregistrée : '
                f'{qte} unité(s) sur « {produit.nom} ».'
            )
            return redirect('liste_mouvements')

        messages.error(request, 'Veuillez corriger les erreurs du formulaire.')
    else:
        formulaire = FormulaireMouvement()

    return render(request, 'stock/mouvements/form.html', {
        'formulaire': formulaire,
        'mode':  'ajout',
        'titre': 'Enregistrer un mouvement de stock',
    })


@admin_requis
def modifier_mouvement(request, pk):
    """Modification réservée à l'admin — inverse l'ancien effet, applique le nouveau."""
    mouvement    = get_object_or_404(MouvementStock, pk=pk)
    ancien_type  = mouvement.type_mouvement
    ancienne_qte = mouvement.quantite

    if request.method == 'POST':
        formulaire = FormulaireMouvement(request.POST, instance=mouvement)
        if formulaire.is_valid():
            nouveau = formulaire.save(commit=False)
            produit = nouveau.produit

            # Annuler l'effet de l'ancien mouvement
            if ancien_type == MouvementStock.ENTREE:
                produit.quantite -= ancienne_qte
            elif ancien_type == MouvementStock.SORTIE:
                produit.quantite += ancienne_qte

            # Appliquer le nouvel effet
            if nouveau.type_mouvement == MouvementStock.ENTREE:
                produit.quantite += nouveau.quantite
            elif nouveau.type_mouvement == MouvementStock.SORTIE:
                if produit.quantite < nouveau.quantite:
                    messages.error(request, 'Stock insuffisant pour cette modification.')
                    return render(request, 'stock/mouvements/form.html', {
                        'formulaire': formulaire, 'mode': 'modification',
                        'titre': 'Modifier le mouvement', 'objet': mouvement,
                    })
                produit.quantite -= nouveau.quantite
            elif nouveau.type_mouvement == MouvementStock.AJUSTEMENT:
                produit.quantite = nouveau.quantite

            produit.quantite = max(0, produit.quantite)
            produit.save()
            nouveau.save()
            messages.success(request, 'Mouvement modifié avec succès.')
            return redirect('liste_mouvements')

        messages.error(request, 'Veuillez corriger les erreurs.')
    else:
        formulaire = FormulaireMouvement(instance=mouvement)

    return render(request, 'stock/mouvements/form.html', {
        'formulaire': formulaire,
        'mode':  'modification',
        'titre': 'Modifier le mouvement',
        'objet': mouvement,
    })


@admin_requis
def supprimer_mouvement(request, pk):
    """Supprime le mouvement et inverse son effet sur le stock (admin uniquement)."""
    mouvement = get_object_or_404(MouvementStock, pk=pk)

    if request.method == 'POST':
        produit = mouvement.produit
        if mouvement.type_mouvement == MouvementStock.ENTREE:
            produit.quantite -= mouvement.quantite
        elif mouvement.type_mouvement == MouvementStock.SORTIE:
            produit.quantite += mouvement.quantite
        produit.quantite = max(0, produit.quantite)
        produit.save()
        mouvement.delete()
        messages.success(request, 'Mouvement supprimé et stock mis à jour.')
        return redirect('liste_mouvements')

    return render(request, 'stock/mouvements/supprimer.html', {'mouvement': mouvement})
