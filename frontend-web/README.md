# FixIt — Frontend web (HTML / CSS / JavaScript)

Interface web responsive qui consomme l'API REST Django (`http://127.0.0.1:8000/api`).
Aucun framework : HTML + CSS + JavaScript vanilla (`fetch`).

## Lancer

```powershell
# 1. Backend (terminal 1)
docker compose up -d
.\.venv\Scripts\python.exe backend\manage.py runserver 127.0.0.1:8000

# 2. Frontend (terminal 2, dans frontend-web)
py -m http.server 5500
```

Puis ouvre **http://127.0.0.1:5500/**

Ou ouvre directement `index.html` dans le navigateur (l'API est en CORS ouvert en dev).

## Pages

| Page | Rôle |
|---|---|
| `index.html` | Accueil : catégories + pros recommandés |
| `login.html` / `register.html` | Authentification JWT (token dans `localStorage`) |
| `professionals.html` | Recherche pros (catégorie, ville, note) |
| `professional.html` | Détail pro (profil MongoDB) + réservation + pros similaires (Neo4j) |
| `dashboard.html` | Espace client/pro : réservations, statuts, paiement simulé, avis, chat, notifications, recommandations |
| `admin.html` | Statistiques + liste des réservations |

## Fichiers

- `css/style.css` — styles (thème sombre, responsive)
- `js/api.js` — client API (`fetch`, JWT, gestion d'erreurs, helpers d'affichage)
