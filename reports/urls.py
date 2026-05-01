# ============================================================
# urls.py - App "reports"
# URLs pour les rapports, alertes et exports
# ============================================================

from django.urls import path
from . import views

urlpatterns = [
    # Page de rapport général avec statistiques et graphiques
    path('rapports/', views.rapport_general, name='rapport_general'),

    # Page des produits en dessous du seuil d'alerte
    path('alertes/', views.alertes_stock, name='alertes_stock'),

    # Exports PDF
    path('export/produits/pdf/',    views.export_produits_pdf,    name='export_produits_pdf'),
    path('export/commandes/pdf/',   views.export_commandes_pdf,   name='export_commandes_pdf'),
    path('export/rapport/pdf/',     views.export_rapport_pdf,     name='export_rapport_pdf'),

    # Exports Excel
    path('export/produits/excel/',  views.export_produits_excel,  name='export_produits_excel'),
    path('export/commandes/excel/', views.export_commandes_excel, name='export_commandes_excel'),
]
