# ============================================================
# views.py - App "suppliers"
# CRUD pour : Fournisseur
# ============================================================

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q

from .models import Fournisseur
from .forms import FormulaireFournisseur
from users.decorators import admin_requis, employe_requis


@employe_requis
def liste_fournisseurs(request):
    recherche = request.GET.get('q', '').strip()
    qs = Fournisseur.objects.all()

    if recherche:
        qs = qs.filter(
            Q(nom__icontains=recherche) |
            Q(email__icontains=recherche) |
            Q(contact_nom__icontains=recherche) |
            Q(telephone__icontains=recherche)
        )

    paginator = Paginator(qs, 10)
    page_obj  = paginator.get_page(request.GET.get('page', 1))

    return render(request, 'suppliers/liste.html', {
        'page_obj':  page_obj,
        'recherche': recherche,
        'total':     qs.count(),
    })


@employe_requis
def detail_fournisseur(request, pk):
    fournisseur = get_object_or_404(Fournisseur, pk=pk)
    produits    = fournisseur.produits.all()
    commandes   = fournisseur.commandes.all()[:5]
    return render(request, 'suppliers/detail.html', {
        'fournisseur': fournisseur,
        'produits':    produits,
        'commandes':   commandes,
    })


@employe_requis
def ajouter_fournisseur(request):
    if request.method == 'POST':
        formulaire = FormulaireFournisseur(request.POST)
        if formulaire.is_valid():
            f = formulaire.save()
            messages.success(request, f'Fournisseur « {f.nom} » ajouté.')
            return redirect('liste_fournisseurs')
        messages.error(request, 'Veuillez corriger les erreurs du formulaire.')
    else:
        formulaire = FormulaireFournisseur()

    return render(request, 'suppliers/form.html', {
        'formulaire': formulaire,
        'mode':  'ajout',
        'titre': 'Ajouter un fournisseur',
    })


@employe_requis
def modifier_fournisseur(request, pk):
    fournisseur = get_object_or_404(Fournisseur, pk=pk)
    if request.method == 'POST':
        formulaire = FormulaireFournisseur(request.POST, instance=fournisseur)
        if formulaire.is_valid():
            formulaire.save()
            messages.success(request, f'Fournisseur « {fournisseur.nom} » modifié.')
            return redirect('detail_fournisseur', pk=pk)
        messages.error(request, 'Veuillez corriger les erreurs du formulaire.')
    else:
        formulaire = FormulaireFournisseur(instance=fournisseur)

    return render(request, 'suppliers/form.html', {
        'formulaire': formulaire,
        'mode':  'modification',
        'titre': f'Modifier : {fournisseur.nom}',
        'objet': fournisseur,
    })


@admin_requis
def supprimer_fournisseur(request, pk):
    fournisseur = get_object_or_404(Fournisseur, pk=pk)
    if request.method == 'POST':
        nom = fournisseur.nom
        try:
            fournisseur.delete()
            messages.success(request, f'Fournisseur « {nom} » supprimé.')
            return redirect('liste_fournisseurs')
        except Exception:
            messages.error(request, f'Impossible de supprimer « {nom} » (commandes ou produits associés).')
            return redirect('detail_fournisseur', pk=pk)
    return render(request, 'suppliers/supprimer.html', {'fournisseur': fournisseur})
