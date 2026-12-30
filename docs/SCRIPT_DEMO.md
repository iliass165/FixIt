# FixIt — Script de démonstration (vidéo J-7 + soutenance 10 min)

## Avant de commencer

- Docker démarré : `docker compose up -d` (5 conteneurs)
- Backend : `.\.venv\Scripts\python.exe backend\manage.py runserver 127.0.0.1:8000`
- Frontend : `py -m http.server 5500 --directory frontend-web`
- Onglets prêts : site (5500), Swagger (`8000/api/docs/`), Neo4j Desktop (`bolt://localhost:7687`)
- Terminal prêt pour MongoDB (`mongosh -u iliass`) et SQL (`sqlcmd`)

## Vidéo de démonstration (6–9 min, à enregistrer avant J-7)

| Temps | Action | Ce qu'on montre |
|---|---|---|
| 0:00–0:30 | Présenter FixIt + l'architecture | Schéma : navigateur → Django → SQL Server / MongoDB / Neo4j |
| 0:30–2:30 | Parcours client sur le site | Page d'accueil → catégorie Plomberie → recherche (Rabat) → profil Yassine (avis, compétences MongoDB) → réservation (date, description) |
| 2:30–3:30 | Les 3 bases en parallèle | SQL Server (SSMS/sqlcmd) : ligne `Reservation` · MongoDB Compass/mongosh : document `demandes_detail` · Neo4j Browser : `(Client)-[:A_RESERVE]->(Service)` |
| 3:30–5:00 | Côté pro + chat | Connexion pro démo → dashboard → Accepter → Démarrer → message dans le chat → Terminer |
| 5:00–6:00 | Paiement + avis | Client : Payer (simulation) → Avis 5 étoiles ; vérifier la note moyenne mise à jour sur la page du pro |
| 6:00–6:45 | Recommandations Neo4j | Écran « Recommandé pour toi » + requête Cypher des pros similaires |
| 6:45–7:45 | Sécurité RBAC | `fixit_app` ne peut pas DELETE (SQL) · `oumnia` ne peut pas écrire (Mongo) · `fixit_reader` ne peut pas créer (Neo4j) |
| 7:45–8:45 | Réplication MongoDB | `rs.status()` → `docker compose stop` du PRIMARY → élection → écriture OK → redémarrage |

## Soutenance orale (10 min strictes — Option A « Données »)

| Segment | Durée | Contenu | Qui |
|---|---|---|---|
| Contexte & architecture | 2 min | Problème, cartographie polyglotte, justification SQL/Mongo/Neo4j | Membre 1 |
| Démonstration applicative | 4 min | Parcours client+pro, les 3 bases alimentées en direct | Membre 1 (mobile) + Membre 2/3 (consoles) |
| Focus Données | 3 min | Schémas hybrides, synchronisation (UUID, upsert, MERGE), requêtes SQL/Mongo/Cypher | Membre 2 + Membre 3 |
| Synthèse & Q/R | 1 min | Acquis, limites (instance unique SQL/Neo4j, chat polling), première question | Tous |

## Comptes de démo à utiliser en démo

- Client : `iliass.client@fixit.local` / `Client2026!`
- Professionnel : `iliass.pro@fixit.local` / `Pro2026!`
- Admin : `admin@fixit.local` / `Admin2026!`
