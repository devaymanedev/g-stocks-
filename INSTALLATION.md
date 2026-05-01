# G-Stocks — Guide d'installation complet

Application web de gestion de stock développée avec Django 5.

---

## Ce dont tu as besoin (prérequis)

Avant de commencer, installe ces deux logiciels sur ton PC :

- **Python 3.11 ou plus** → https://www.python.org/downloads/
  - Pendant l'installation, coche bien la case **"Add Python to PATH"**
- **Git** → https://git-scm.com/downloads

Pour vérifier que tout est bien installé, ouvre un terminal et tape :

```
python --version
git --version
```

Si tu vois les numéros de version, c'est bon.

---

## Étape 1 — Cloner le projet

Ouvre un terminal (PowerShell ou CMD) et tape :

```bash
git clone https://github.com/devaymanedev/g-stocks-.git
```

Ensuite entre dans le dossier :

```bash
cd g-stocks-
```

---

## Étape 2 — Créer l'environnement virtuel

L'environnement virtuel isole les packages du projet pour ne pas mélanger avec le reste de ton PC.

**Sur Windows :**
```bash
python -m venv venv
```

**Activer l'environnement virtuel :**
```bash
.\venv\Scripts\activate
```

Tu verras `(venv)` apparaître au début de ta ligne de commande. C'est normal, ça veut dire que l'environnement est actif.

> **Important :** tu dois activer le venv à chaque fois que tu ouvres un nouveau terminal.

---

## Étape 3 — Installer les dépendances

Toutes les librairies nécessaires sont listées dans `requirements.txt`.
Une seule commande pour tout installer :

```bash
pip install -r requirements.txt
```

Cela va installer :
| Package | Version | Rôle |
|---------|---------|------|
| Django | 5.2.13 | Framework web principal |
| Pillow | 12.2.0 | Gestion des images (photos produits) |
| reportlab | 4.4.10 | Génération des fichiers PDF |
| openpyxl | 3.1.5 | Génération des fichiers Excel |

---

## Étape 4 — Créer la base de données

Cette commande crée toutes les tables dans la base de données SQLite :

```bash
python manage.py migrate
```

Tu verras une liste de migrations s'afficher avec `OK` à côté de chacune.

---

## Étape 5 — Créer un compte administrateur

```bash
python manage.py createsuperuser
```

Le terminal va te demander :
- **Username** : tape un nom d'utilisateur (ex: `admin`)
- **Email** : optionnel, tu peux appuyer sur Entrée pour passer
- **Password** : tape un mot de passe (minimum 8 caractères)
- **Password (again)** : retape le même mot de passe

> Ce compte te donnera accès à toutes les fonctionnalités de l'application.

---

## Étape 6 — Lancer le serveur

```bash
python manage.py runserver
```

Tu verras ce message dans le terminal :

```
Starting development server at http://127.0.0.1:8000/
Quit the server with CTRL-BREAK.
```

---

## Étape 7 — Ouvrir l'application

Ouvre ton navigateur et va sur :

```
http://127.0.0.1:8000
```

Connecte-toi avec le compte superuser que tu as créé à l'étape 5.

---

## Créer d'autres comptes (optionnel)

Une fois connecté en admin, tu peux créer des comptes employé et client
directement depuis l'interface Django Admin :

```
http://127.0.0.1:8000/admin/
```

Ou bien un client peut s'inscrire lui-même via le bouton **"S'inscrire"**
sur la page d'accueil (il aura automatiquement le rôle client).

---

## Les 3 rôles disponibles

| Rôle | Ce qu'il peut faire |
|------|-------------------|
| **Admin** | Tout : produits, fournisseurs, commandes, rapports, exports PDF/Excel |
| **Employé** | Gérer les produits, fournisseurs, mouvements de stock, commandes |
| **Client** | Voir les produits, passer et suivre ses propres commandes |

---

## Arrêter le serveur

Dans le terminal où le serveur tourne, appuie sur :

```
Ctrl + C
```

---

## Résumé des commandes (copie-colle rapide)

```bash
# 1. Cloner
git clone https://github.com/devaymanedev/g-stocks-.git
cd g-stocks-

# 2. Créer et activer le venv
python -m venv venv
.\venv\Scripts\activate

# 3. Installer les packages
pip install -r requirements.txt

# 4. Créer la base de données
python manage.py migrate

# 5. Créer un compte admin
python manage.py createsuperuser

# 6. Lancer l'application
python manage.py runserver
```

Puis ouvrir : **http://127.0.0.1:8000**

---

## Problèmes fréquents

**"python n'est pas reconnu comme commande"**
→ Python n'est pas dans le PATH. Désinstalle et réinstalle Python en cochant "Add Python to PATH".

**"pip n'est pas reconnu"**
→ Même problème que ci-dessus, ou le venv n'est pas activé.

**"No module named django"**
→ Le venv n'est pas activé. Tape `.\venv\Scripts\activate` d'abord.

**La page ne s'affiche pas dans le navigateur**
→ Vérifie que le serveur tourne bien (tu dois voir le message "Starting development server" dans le terminal).
