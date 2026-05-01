# ============================================================
# settings.py - Configuration principale de Django pour G-Stocks
# ============================================================

from pathlib import Path

# BASE_DIR est le chemin racine du projet (là où se trouve manage.py)
BASE_DIR = Path(__file__).resolve().parent.parent


# ============================================================
# SÉCURITÉ
# ============================================================

# Clé secrète utilisée pour signer les cookies et les tokens.
# NE JAMAIS la partager ni la mettre sur GitHub en production !
SECRET_KEY = 'django-insecure-@-)ep(cz3vkmj_p4)=&7ou=qpbxp%%1zy7^s_^45vn3jw3n0^t'

# En mode développement, DEBUG=True affiche les erreurs détaillées dans le navigateur.
# En production, mettre False obligatoirement.
DEBUG = True

# Hôtes autorisés à accéder à l'application.
# En développement, on laisse vide. En production : ['monsiteaudomaine.com']
ALLOWED_HOSTS = ['localhost', '127.0.0.1']


# ============================================================
# APPLICATIONS INSTALLÉES
# ============================================================

INSTALLED_APPS = [
    # Applications Django natives
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Nos applications métier G-Stocks
    'users',       # Gestion des utilisateurs avec rôles
    'stock',       # Produits, catégories, mouvements de stock
    'suppliers',   # Fournisseurs
    'orders',      # Commandes
    'reports',     # Rapports et statistiques
]

# ============================================================
# MIDDLEWARE (les "gardes" qui traitent chaque requête HTTP)
# ============================================================

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',       # Protection CSRF (sécurité des formulaires)
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'


# ============================================================
# TEMPLATES (moteur de rendu des pages HTML)
# ============================================================

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        # DIRS : dossiers où Django cherche les templates globaux (base.html, etc.)
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,   # Django cherche aussi dans chaque app/templates/
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                # Injecte nb_alertes (produits sous seuil) dans tous les templates
                'stock.context_processors.nb_alertes_context',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'


# ============================================================
# BASE DE DONNÉES
# ============================================================

# SQLite en développement : simple fichier db.sqlite3 dans le dossier racine
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}


# ============================================================
# MODÈLE UTILISATEUR PERSONNALISÉ
# ============================================================

# On indique à Django d'utiliser notre modèle Utilisateur personnalisé
# au lieu du User par défaut. TRÈS IMPORTANT : doit être défini AVANT les migrations.
AUTH_USER_MODEL = 'users.Utilisateur'


# ============================================================
# VALIDATION DES MOTS DE PASSE
# ============================================================

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]


# ============================================================
# INTERNATIONALISATION
# ============================================================

LANGUAGE_CODE = 'fr-fr'   # Interface en français
TIME_ZONE = 'Europe/Paris' # Fuseau horaire de Paris
USE_I18N = True
USE_TZ = True


# ============================================================
# FICHIERS STATIQUES (CSS, JS, images du projet)
# ============================================================

STATIC_URL = '/static/'
# Dossier où Django collecte tous les fichiers statiques (pour la production)
STATIC_ROOT = BASE_DIR / 'staticfiles'
# Dossiers supplémentaires où chercher des fichiers statiques
STATICFILES_DIRS = [BASE_DIR / 'static']


# ============================================================
# FICHIERS MEDIA (photos uploadées par les utilisateurs)
# ============================================================

MEDIA_URL = '/media/'
# Dossier physique où les fichiers uploadés sont stockés
MEDIA_ROOT = BASE_DIR / 'media'


# ============================================================
# AUTHENTIFICATION
# ============================================================

# Page vers laquelle rediriger si l'utilisateur n'est pas connecté
LOGIN_URL = '/login/'

# Page vers laquelle rediriger après une connexion réussie
# (notre vue connexion() gère la redirection par rôle, donc '/' suffit)
LOGIN_REDIRECT_URL = '/'

# Page vers laquelle rediriger après une déconnexion
LOGOUT_REDIRECT_URL = '/login/'


# ============================================================
# CLÉ PRIMAIRE PAR DÉFAUT
# ============================================================

# BigAutoField = entiers 64 bits (plus grand que AutoField 32 bits)
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# ============================================================
# MESSAGES (notifications flash)
# ============================================================

from django.contrib.messages import constants as messages

# On personnalise les classes CSS des messages pour Bootstrap 5
MESSAGE_TAGS = {
    messages.DEBUG: 'secondary',
    messages.INFO: 'info',
    messages.SUCCESS: 'success',
    messages.WARNING: 'warning',
    messages.ERROR: 'danger',
}
