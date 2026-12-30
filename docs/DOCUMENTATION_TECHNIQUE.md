# FixIt — Documentation technique

## 1. Vue d'ensemble

FixIt est une plateforme web de mise en relation entre clients et professionnels de services à domicile (plomberie, électricité, peinture, nettoyage, informatique, climatisation).

Architecture polyglotte :

- **Frontend** : HTML / CSS / JavaScript vanilla (`frontend-web/`), `fetch` vers l'API, JWT dans `localStorage`
- **Backend** : Django 5 + Django REST Framework (`backend/`), Python 3.12
- **Persistance** : SQL Server (relationnel), MongoDB (documents, Replica Set), Neo4j Enterprise (graphe), conteneurisés avec Docker Compose

Le navigateur ne parle jamais directement aux bases : tout passe par l'API Django, qui orchestre les 3 systèmes.

## 2. Répartition des données

| Base | Rôle | Contenu |
|---|---|---|
| SQL Server (base `FixIt`) | Vérité transactionnelle | `Utilisateur`, `Client`, `Professionnel`, `CategorieService`, `Service`, `ProfessionnelService`, `Disponibilite`, `Reservation`, `Paiement`, `Evaluation` |
| MongoDB (base `fixit`) | Contenu riche et flexible | `profils_detail`, `demandes_detail`, `conversations`, `messages`, `avis`, `notifications`, `historiques` |
| Neo4j | Relations + recommandations | Nœuds `Client`, `Professionnel`, `Service`, `Categorie`, `Ville` ; relations `PROPOSE`/`PROFESSIONNEL_PROPOSE_SERVICE`, `A_RESERVE`/`CLIENT_DEMANDE_SERVICE`, `CLIENT_RESERVE_PROFESSIONNEL`, `A_NOTE`, `SITUE_DANS`/`PROFESSIONNEL_SITUE_A`, `HABITE_DANS`, `APPARTIENT_A` |

Les 3 bases partagent les mêmes identifiants numériques (ex. `reservation_id = 5` dans SQL Server, MongoDB et le graphe).

## 3. Synchronisation

Point d'entrée unique : le backend Django.

- Création d'une réservation → ligne SQL + document `demandes_detail` + conversation MongoDB + relations Neo4j (`sync_booking`)
- Changement de statut → SQL + notification MongoDB
- Avis → SQL (`Evaluation` + recalcul `note_moyenne`) + document `avis` MongoDB + relation `A_NOTE` Neo4j
- Inscription professionnel → SQL + nœud Neo4j (`sync_professional`)

Les écritures MongoDB sont des **upserts** (par `reservation_id` / `professionnel_id`) et Neo4j utilise **`MERGE`** : la resynchronisation est rejouable sans doublons. Si MongoDB/Neo4j est indisponible, la réservation SQL reste valide (pas de transaction distribuée).

## 4. Sécurité (RBAC)

Aucun compte administrateur (`sa`, root MongoDB, admin Neo4j) n'est utilisé par l'application.

| Composant | Comptes dédiés |
|---|---|
| SQL Server | `fixit_app` (SELECT/INSERT/UPDATE table par table, pas de DELETE) · `fixit_ro` (SELECT) |
| MongoDB | `iliass` (root, admin), `riham` (readWrite sur `fixit`), `oumnia` (read) — authSource `admin`, keyfile interne au Replica Set |
| Neo4j | `fixit_writer` + `fixit_writer_appli` (MATCH/CREATE/SET PROPERTY), `fixit_reader` (MATCH) |

Secrets dans `.env` racine (ignoré par Git) ; `.env.example` commité. Côté API : JWT (SimpleJWT) + permissions par rôle (`client` / `professionnel` / `admin`).

## 5. Disponibilité

- **MongoDB** : Replica Set `rs0` (3 nœuds Docker) — réplication et failover **testés** (arrêt du PRIMARY → élection → écritures maintenues).
- **SQL Server / Neo4j** : instance unique en développement (limite documentée ; cluster = perspective).

## 6. API (principaux endpoints)

Base : `http://127.0.0.1:8000/api/` — documentation Swagger sur `/api/docs/`.

| Méthode | Endpoint | Base(s) |
|---|---|---|
| POST | `/auth/register/` · `/auth/login/` · `GET/PATCH /auth/me/` | SQL Server |
| GET/POST/PATCH/DELETE | `/auth/admin/users/` (admin) | SQL Server |
| GET | `/catalog/categories/` · `/catalog/services/` (publique) ; POST/DELETE admin | SQL Server |
| GET | `/professionals/?categorie=&ville=&note_min=` · `/professionals/{id}/` | SQL Server + MongoDB |
| GET | `/professionals/{id}/availability/` · `.../similar/` | SQL Server / Neo4j |
| POST/GET | `/bookings/` · `PATCH /bookings/{id}/statut/` | SQL + Mongo + Neo4j |
| POST | `/payments/` (simulation) | SQL Server (+ notif Mongo) |
| POST | `/reviews/` (après terminée uniquement) | SQL + Mongo + Neo4j |
| GET/POST | `/chat/messages/` · `GET /chat/notifications/` | MongoDB |
| GET | `/recommendations/clients/{id}/` | Neo4j |

## 7. Lancement

```powershell
docker compose up -d
.\.venv\Scripts\python.exe backend\manage.py runserver 127.0.0.1:8000   # terminal 1
py -m http.server 5500 --directory frontend-web                          # terminal 2
# http://127.0.0.1:5500/
```

## 8. Points techniques notables

- Django 5.0 + `mssql-django` 1.5 (limite `django<5.1`) ; Python 3.12 + ODBC 18.
- Modèles `managed=False` : le schéma SQL Server vient de `schema.sql` ; `fixit_app` n'ayant pas `CREATE TABLE`, aucune migration Django n'est exécutée (`MIGRATION_MODULES = None`).
- Table `ProfessionnelService` sans colonne `id` (PK composite) : les services d'un pro sont lus en SQL brut dans le serializer.
- MongoDB depuis Windows : l'URI Replica Set pousse les noms Docker `mongo1/2/3` (non résolus sur l'hôte) → connexion directe sur le PRIMARY via les ports hôtes (`MONGO_DIRECT_URI`, 27017/27018/27019), découverte par `hello.isWritablePrimary`.
- Neo4j Enterprise nécessaire pour le RBAC ; le rôle writer a reçu `GRANT SET PROPERTY` en plus de `CREATE`.
