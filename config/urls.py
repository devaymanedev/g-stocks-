# ============================================================
# urls.py - Configuration principale des URLs de G-Stocks
# ============================================================

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),

    # App users : login, logout, register, dashboards, accueil
    path('', include('users.urls')),

    # App stock : catégories, produits, mouvements
    path('', include('stock.urls')),

    # App suppliers : fournisseurs
    path('', include('suppliers.urls')),

    # App orders : commandes
    path('', include('orders.urls')),

    # App reports : rapports, alertes, exports PDF/Excel
    path('', include('reports.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL,  document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
