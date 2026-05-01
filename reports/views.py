# ============================================================
# views.py - App "reports"
# Rapports, alertes stock, exports PDF et Excel
#
# Concepts Django utilisés :
#   - Aggregate (Sum, Count, Avg) → calculs SQL côté serveur
#   - ExpressionWrapper → opérations arithmétiques sur colonnes
#   - TruncDate → regrouper par jour pour les graphiques
#   - F objects → comparer deux colonnes de la même table
#   - ReportLab → génération de PDF
#   - openpyxl → génération de fichiers Excel
# ============================================================

import io
import json
from datetime import timedelta, datetime

from django.shortcuts import render
from django.http import HttpResponse
from django.utils import timezone
from django.db.models import (
    Sum, Count, F, ExpressionWrapper, DecimalField
)
from django.db.models.functions import TruncDate

from stock.models import Produit, Categorie, MouvementStock
from orders.models import Commande
from suppliers.models import Fournisseur
from users.decorators import admin_requis, connexion_requise


# ============================================================
# RAPPORT GÉNÉRAL  GET /rapports/
# ============================================================

@admin_requis
def rapport_general(request):
    """
    Tableau de bord analytique réservé à l'administrateur.
    Affiche des KPIs globaux et des graphiques Chart.js.
    Accepte des filtres de dates via les paramètres GET : date_debut, date_fin.
    """
    today = timezone.now().date()

    # Récupération des dates depuis les paramètres GET
    date_fin_str   = request.GET.get('date_fin', '')
    date_debut_str = request.GET.get('date_debut', '')

    # Parsing des dates (format HTML date input : YYYY-MM-DD)
    try:
        date_fin = datetime.strptime(date_fin_str, '%Y-%m-%d').date() if date_fin_str else today
    except ValueError:
        date_fin = today

    try:
        date_debut = datetime.strptime(date_debut_str, '%Y-%m-%d').date() if date_debut_str else today - timedelta(days=30)
    except ValueError:
        date_debut = today - timedelta(days=30)

    # ---- KPIs globaux (tous les temps) ----

    total_produits  = Produit.objects.count()
    nb_categories   = Categorie.objects.count()
    nb_fournisseurs = Fournisseur.objects.count()

    # ExpressionWrapper encapsule l'opération arithmétique pour que Django
    # sache quel type SQL retourner (DecimalField ici).
    valeur_stock = Produit.objects.aggregate(
        total=Sum(
            ExpressionWrapper(F('prix') * F('quantite'), output_field=DecimalField())
        )
    )['total'] or 0

    nb_produits_alerte = Produit.objects.filter(quantite__lte=F('seuil_alerte')).count()

    # ---- KPIs sur la période filtrée ----

    commandes_periode = Commande.objects.filter(
        date_commande__date__gte=date_debut,
        date_commande__date__lte=date_fin,
    )
    nb_commandes     = commandes_periode.count()
    valeur_commandes = commandes_periode.aggregate(
        total=Sum(
            ExpressionWrapper(F('prix_unitaire') * F('quantite'), output_field=DecimalField())
        )
    )['total'] or 0

    mouvements_periode = MouvementStock.objects.filter(
        date_mouvement__date__gte=date_debut,
        date_mouvement__date__lte=date_fin,
    )
    nb_mouvements = mouvements_periode.count()

    # ---- Données Chart.js : mouvements par jour (graphique en barres) ----
    # TruncDate regroupe les DateTimeField par leur date (sans l'heure)
    mouvs_par_jour = (
        mouvements_periode
        .annotate(jour=TruncDate('date_mouvement'))
        .values('jour')
        .annotate(nb=Count('id'))
        .order_by('jour')
    )
    mouvs_labels = json.dumps([str(m['jour']) for m in mouvs_par_jour])
    mouvs_data   = json.dumps([m['nb']        for m in mouvs_par_jour])

    # ---- Données Chart.js : produits par catégorie (graphique en anneau) ----
    cats_data = (
        Categorie.objects
        .annotate(nb=Count('produits'))
        .values('nom', 'nb')
        .order_by('-nb')
    )
    categories_labels = json.dumps([c['nom'] for c in cats_data])
    categories_data   = json.dumps([c['nb']  for c in cats_data])

    # ---- Top 5 produits par valeur de stock ----
    top_produits = Produit.objects.annotate(
        valeur=ExpressionWrapper(F('prix') * F('quantite'), output_field=DecimalField())
    ).select_related('categorie').order_by('-valeur')[:5]

    # ---- Répartition des commandes par statut (sur la période) ----
    commandes_par_statut = list(
        commandes_periode.values('statut').annotate(nb=Count('id'))
    )

    return render(request, 'reports/rapports.html', {
        'date_debut':           date_debut,
        'date_fin':             date_fin,
        'total_produits':       total_produits,
        'nb_categories':        nb_categories,
        'nb_fournisseurs':      nb_fournisseurs,
        'valeur_stock':         valeur_stock,
        'nb_produits_alerte':   nb_produits_alerte,
        'nb_commandes':         nb_commandes,
        'valeur_commandes':     valeur_commandes,
        'nb_mouvements':        nb_mouvements,
        'mouvs_labels':         mouvs_labels,
        'mouvs_data':           mouvs_data,
        'categories_labels':    categories_labels,
        'categories_data':      categories_data,
        'top_produits':         top_produits,
        'commandes_par_statut': commandes_par_statut,
    })


# ============================================================
# ALERTES STOCK  GET /alertes/
# ============================================================

@connexion_requise
def alertes_stock(request):
    """
    Liste des produits dont le stock est inférieur ou égal au seuil d'alerte.
    Accessible à tous les utilisateurs connectés.
    Chaque ligne propose un bouton de réapprovisionnement (commande pré-remplie).
    """
    produits_alerte = (
        Produit.objects
        .filter(quantite__lte=F('seuil_alerte'))
        .select_related('categorie', 'fournisseur')
        .order_by('quantite')  # Les plus critiques (stock le plus bas) en premier
    )

    return render(request, 'reports/alertes.html', {
        'produits_alerte': produits_alerte,
        'nb_alertes':      produits_alerte.count(),
    })


# ============================================================
# FONCTIONS UTILITAIRES PDF  (ReportLab)
# ============================================================

def _style_entete_pdf():
    """Retourne les commandes de style communes pour les tableaux PDF."""
    from reportlab.lib import colors
    return [
        ('BACKGROUND',    (0, 0), (-1, 0),  colors.HexColor('#2c3e50')),
        ('TEXTCOLOR',     (0, 0), (-1, 0),  colors.white),
        ('FONTNAME',      (0, 0), (-1, 0),  'Helvetica-Bold'),
        ('FONTSIZE',      (0, 0), (-1, 0),  9),
        ('FONTSIZE',      (0, 1), (-1, -1), 8),
        ('ALIGN',         (0, 0), (-1, -1), 'CENTER'),
        ('TOPPADDING',    (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('GRID',          (0, 0), (-1, -1), 0.5, colors.HexColor('#dee2e6')),
    ]


def _alterner_lignes_pdf(cmds, nb_lignes):
    """Ajoute une couleur gris clair sur les lignes paires."""
    from reportlab.lib import colors
    couleur = colors.HexColor('#f8f9fa')
    for i in range(1, nb_lignes):
        if i % 2 == 0:
            cmds.append(('BACKGROUND', (0, i), (-1, i), couleur))
    return cmds


# ============================================================
# EXPORTS PDF
# ============================================================

@admin_requis
def export_produits_pdf(request):
    """Génère et télécharge un PDF listant tous les produits."""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import cm
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=1*cm, leftMargin=1*cm,
        topMargin=1.5*cm, bottomMargin=1*cm
    )
    styles   = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("G-Stocks — Liste des produits", styles['Title']))
    elements.append(Paragraph(
        f"Généré le {timezone.now().strftime('%d/%m/%Y à %H:%M')}",
        styles['Normal']
    ))
    elements.append(Spacer(1, 0.5*cm))

    donnees = [['Référence', 'Produit', 'Catégorie', 'Prix (€)', 'Stock', 'Alerte']]
    for p in Produit.objects.select_related('categorie').order_by('nom'):
        donnees.append([
            p.reference or '—',
            p.nom,
            p.categorie.nom,
            str(p.prix),
            str(p.quantite),
            'OUI' if p.est_en_alerte() else 'OK',
        ])

    table = Table(donnees, colWidths=[2.5*cm, 6*cm, 3.5*cm, 2.5*cm, 2*cm, 2*cm])
    cmds  = _alterner_lignes_pdf(_style_entete_pdf(), len(donnees))
    table.setStyle(TableStyle(cmds))
    elements.append(table)

    doc.build(elements)
    buffer.seek(0)

    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="produits_gstocks.pdf"'
    return response


@admin_requis
def export_commandes_pdf(request):
    """Génère et télécharge un PDF listant toutes les commandes."""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import cm
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=1*cm, leftMargin=1*cm,
        topMargin=1.5*cm, bottomMargin=1*cm
    )
    styles   = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("G-Stocks — Liste des commandes", styles['Title']))
    elements.append(Paragraph(
        f"Généré le {timezone.now().strftime('%d/%m/%Y à %H:%M')}",
        styles['Normal']
    ))
    elements.append(Spacer(1, 0.5*cm))

    donnees = [['#', 'Produit', 'Fournisseur', 'Qté', 'Statut', 'Date']]
    for c in Commande.objects.select_related('produit', 'fournisseur').order_by('-date_commande'):
        donnees.append([
            f'#{c.pk}',
            c.produit.nom[:30],
            c.fournisseur.nom[:25],
            str(c.quantite),
            c.get_statut_display(),
            c.date_commande.strftime('%d/%m/%Y'),
        ])

    table = Table(donnees, colWidths=[1.5*cm, 5.5*cm, 4.5*cm, 1.5*cm, 2.5*cm, 3*cm])
    cmds  = _style_entete_pdf()
    cmds.append(('ALIGN', (1, 1), (2, -1), 'LEFT'))
    cmds  = _alterner_lignes_pdf(cmds, len(donnees))
    table.setStyle(TableStyle(cmds))
    elements.append(table)

    doc.build(elements)
    buffer.seek(0)

    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="commandes_gstocks.pdf"'
    return response


@admin_requis
def export_rapport_pdf(request):
    """Génère un rapport PDF de synthèse avec les KPIs principaux."""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import cm
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=2*cm, leftMargin=2*cm,
        topMargin=2*cm, bottomMargin=2*cm
    )
    styles   = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("G-Stocks — Rapport de synthèse", styles['Title']))
    elements.append(Paragraph(
        f"Généré le {timezone.now().strftime('%d/%m/%Y à %H:%M')}",
        styles['Normal']
    ))
    elements.append(Spacer(1, 1*cm))

    valeur_stock = Produit.objects.aggregate(
        total=Sum(ExpressionWrapper(F('prix') * F('quantite'), output_field=DecimalField()))
    )['total'] or 0

    kpi_data = [
        ['Indicateur', 'Valeur'],
        ['Total produits',          str(Produit.objects.count())],
        ['Total catégories',        str(Categorie.objects.count())],
        ['Total fournisseurs',      str(Fournisseur.objects.count())],
        ['Valeur totale du stock',  f'{valeur_stock:.2f} €'],
        ['Produits en alerte',      str(Produit.objects.filter(quantite__lte=F('seuil_alerte')).count())],
        ['Total commandes',         str(Commande.objects.count())],
        ['Total mouvements stock',  str(MouvementStock.objects.count())],
    ]

    kpi_table = Table(kpi_data, colWidths=[9*cm, 9*cm])
    cmds      = _alterner_lignes_pdf(_style_entete_pdf(), len(kpi_data))
    kpi_table.setStyle(TableStyle(cmds))
    elements.append(kpi_table)

    doc.build(elements)
    buffer.seek(0)

    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="rapport_gstocks.pdf"'
    return response


# ============================================================
# EXPORTS EXCEL  (openpyxl)
# ============================================================

@admin_requis
def export_produits_excel(request):
    """
    Génère et télécharge un fichier Excel listant tous les produits.
    Les lignes en alerte sont surlignées en rouge.
    """
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Produits'

    en_tetes = [
        'Référence', 'Produit', 'Catégorie', 'Fournisseur',
        'Prix (€)', 'Stock', 'Seuil alerte', 'Valeur stock (€)', 'En alerte'
    ]
    ws.append(en_tetes)

    # Style en-tête : fond sombre, texte blanc, gras
    fill_entete = PatternFill('solid', fgColor='2C3E50')
    for cell in ws[1]:
        cell.font      = Font(bold=True, color='FFFFFF')
        cell.fill      = fill_entete
        cell.alignment = Alignment(horizontal='center')

    fill_paire  = PatternFill('solid', fgColor='F8F9FA')  # Ligne paire
    fill_alerte = PatternFill('solid', fgColor='FADBD8')  # Produit en alerte

    for i, p in enumerate(Produit.objects.select_related('categorie', 'fournisseur').order_by('nom'), start=2):
        en_alerte = p.est_en_alerte()
        ws.append([
            p.reference or '',
            p.nom,
            p.categorie.nom,
            p.fournisseur.nom if p.fournisseur else '',
            float(p.prix),
            p.quantite,
            p.seuil_alerte,
            float(p.prix * p.quantite),
            'OUI' if en_alerte else 'NON',
        ])
        fill = fill_alerte if en_alerte else (fill_paire if i % 2 == 0 else None)
        if fill:
            for cell in ws[i]:
                cell.fill = fill

    for col, larg in enumerate([12, 30, 15, 20, 10, 8, 12, 15, 10], start=1):
        ws.column_dimensions[ws.cell(1, col).column_letter].width = larg

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)

    response = HttpResponse(
        buffer,
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename="produits_gstocks.xlsx"'
    return response


@admin_requis
def export_commandes_excel(request):
    """Génère et télécharge un fichier Excel listant toutes les commandes."""
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Commandes'

    en_tetes = [
        '#', 'Produit', 'Fournisseur', 'Quantité',
        'Prix unitaire (€)', 'Montant total (€)',
        'Statut', 'Date commande', 'Livraison prévue', 'Créée par'
    ]
    ws.append(en_tetes)

    fill_entete = PatternFill('solid', fgColor='2C3E50')
    for cell in ws[1]:
        cell.font      = Font(bold=True, color='FFFFFF')
        cell.fill      = fill_entete
        cell.alignment = Alignment(horizontal='center')

    fill_paire = PatternFill('solid', fgColor='F8F9FA')

    for i, c in enumerate(
        Commande.objects.select_related('produit', 'fournisseur', 'cree_par').order_by('-date_commande'),
        start=2
    ):
        montant  = float(c.prix_unitaire * c.quantite) if c.prix_unitaire else ''
        createur = (c.cree_par.get_full_name() or c.cree_par.username) if c.cree_par else ''
        ws.append([
            c.pk,
            c.produit.nom,
            c.fournisseur.nom,
            c.quantite,
            float(c.prix_unitaire) if c.prix_unitaire else '',
            montant,
            c.get_statut_display(),
            c.date_commande.strftime('%d/%m/%Y'),
            c.date_livraison_prevue.strftime('%d/%m/%Y') if c.date_livraison_prevue else '',
            createur,
        ])
        if i % 2 == 0:
            for cell in ws[i]:
                cell.fill = fill_paire

    for col, larg in enumerate([5, 30, 25, 10, 15, 15, 15, 15, 15, 20], start=1):
        ws.column_dimensions[ws.cell(1, col).column_letter].width = larg

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)

    response = HttpResponse(
        buffer,
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename="commandes_gstocks.xlsx"'
    return response
