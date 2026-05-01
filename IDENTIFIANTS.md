# Identifiants de connexion — G-Stocks

## Accès à l'interface d'administration Django
URL : http://127.0.0.1:8000/admin/

---

## Comptes principaux

| Rôle             | Username  | Mot de passe  | Dashboard attendu              | Accès admin |
|------------------|-----------|---------------|-------------------------------|-------------|
| Superutilisateur | aymane    | Aymane1234!   | /dashboard/admin/             | OUI         |
| Administrateur   | admin     | Admin1234!    | /dashboard/admin/             | OUI         |
| Employé          | employe1  | Employe1234!  | /dashboard/employe/           | NON         |
| Employé          | employe2  | Employe1234!  | /dashboard/employe/           | NON         |
| Client           | client1   | Client1234!   | /dashboard/client/            | NON         |
| Client           | client2   | Client1234!   | /dashboard/client/            | NON         |

---

## URLs de l'application (Phase 2)

| URL                    | Description                                       |
|------------------------|---------------------------------------------------|
| /                      | Page d'accueil (redirection auto si connecté)     |
| /login/                | Formulaire de connexion                           |
| /logout/               | Déconnexion (POST)                                |
| /register/             | Inscription client uniquement                     |
| /acces-refuse/         | Page 403 — accès refusé                          |
| /dashboard/admin/      | Tableau de bord administrateur                    |
| /dashboard/employe/    | Tableau de bord employé                           |
| /dashboard/client/     | Tableau de bord client                            |
| /admin/                | Interface d'administration Django (superuser)     |

---

## Scénarios de test — Phase 2

### Test 1 : Login admin
1. Aller sur http://127.0.0.1:8000/login/
2. Username : `aymane` / Password : `Aymane1234!`
3. Résultat attendu : redirection vers /dashboard/admin/

### Test 2 : Login employé
1. Aller sur http://127.0.0.1:8000/login/
2. Username : `employe1` / Password : `Employe1234!`
3. Résultat attendu : redirection vers /dashboard/employe/

### Test 3 : Login client
1. Aller sur http://127.0.0.1:8000/login/
2. Username : `client1` / Password : `Client1234!`
3. Résultat attendu : redirection vers /dashboard/client/

### Test 4 : Accès interdit (client → admin dashboard)
1. Connecter `client1`
2. Aller manuellement sur http://127.0.0.1:8000/dashboard/admin/
3. Résultat attendu : redirection vers /acces-refuse/ avec message d'erreur

### Test 5 : Visiteur non connecté
1. Ouvrir un onglet privé (pas de session)
2. Aller sur http://127.0.0.1:8000/dashboard/admin/
3. Résultat attendu : message "Vous devez être connecté" + redirection

### Test 6 : Inscription nouveau client
1. Aller sur http://127.0.0.1:8000/register/
2. Remplir tous les champs avec un nouveau username
3. Résultat attendu : compte créé + message de succès + redirection /login/

### Test 7 : Logout
1. Connecté avec n'importe quel compte
2. Cliquer "Se déconnecter" dans la navbar
3. Résultat attendu : session supprimée + message "Déconnecté" + redirection /login/

### Test 8 : Page d'accueil
1. Non connecté : aller sur http://127.0.0.1:8000/
2. Résultat attendu : page de bienvenue avec boutons Login/Register

---

## Notes importantes

- Le `!` en fin de mot de passe est obligatoire (Django rejette les mots de passe trop simples).
- Les comptes `employe` et `client` n'ont PAS accès à l'admin Django (/admin/).
- En cas de perte de mot de passe, utiliser :
  ```
  venv\Scripts\python manage.py changepassword <username>
  ```
