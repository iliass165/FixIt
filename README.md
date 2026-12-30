# FixIt — Plateforme web de réservation de services à domicile

Plateforme web (HTML/CSS/JavaScript) mettant en relation des clients avec des professionnels qualifiés (plomberie, électricité, peinture, nettoyage, informatique, climatisation), avec recherche, réservation, messagerie, avis et recommandations.

Projet **NoSQL et Big Data (4IIR, 2026/2027)** — architecture polyglotte.

## Architecture

| Composant | Technologie | Rôle |
|---|---|---|
| Frontend web | HTML / CSS / JavaScript | Interfaces client, professionnel, administrateur (responsive, navigateur) |
| Backend | Django + Django REST Framework | API REST + JWT, orchestration des 3 bases |
| Base relationnelle | SQL Server | Utilisateurs, réservations, paiements, évaluations, disponibilités |
| Base documents | MongoDB (Replica Set `rs0`, 3 nœuds) | Profils détaillés, demandes/photos, conversations, messages, avis, notifications, historiques |
| Base graphe | Neo4j Enterprise | Relations client/professionnel/service/ville, recommandations |

Principe : **SQL Server = transactions · MongoDB = contenu riche · Neo4j = relations et recommandations.**
Les bases sont reliées par les mêmes identifiants (`id = 1` en démo) et synchronisées par le backend Django.

## Prérequis

- Docker Desktop (démarré)
- PowerShell (Windows) ou un terminal bash

## Installation — les 3 bases (Docker)

```powershell
Copy-Item .env.example .env   # puis adapter les mots de passe dans .env (jamais commité)
docker compose up -d
docker compose ps             # 5 conteneurs Up attendus
```

> ⚠️ `.env` doit contenir `MSSQL_SA_PASSWORD` et `NEO4J_PASSWORD`. Sans eux, `docker compose` s'arrête avec une erreur explicite.

### 1) SQL Server

```powershell
docker cp .\schema.sql fixit-sqlserver:/tmp/schema.sql
docker exec fixit-sqlserver /opt/mssql-tools18/bin/sqlcmd -S localhost -U sa -P $env:MSSQL_SA_PASSWORD -C -i /tmp/schema.sql
docker cp .\roles.sql fixit-sqlserver:/tmp/roles.sql
docker exec fixit-sqlserver /opt/mssql-tools18/bin/sqlcmd -S localhost -U sa -P $env:MSSQL_SA_PASSWORD -C -i /tmp/roles.sql
docker cp .\seed.sql fixit-sqlserver:/tmp/seed.sql
docker exec fixit-sqlserver /opt/mssql-tools18/bin/sqlcmd -S localhost -U sa -P $env:MSSQL_SA_PASSWORD -C -d FixIt -i /tmp/seed.sql
docker cp .\seed2.sql fixit-sqlserver:/tmp/seed2.sql
docker exec fixit-sqlserver /opt/mssql-tools18/bin/sqlcmd -S localhost -U sa -P $env:MSSQL_SA_PASSWORD -C -d FixIt -i /tmp/seed2.sql
```

La base `FixIt` doit être créée au préalable : `CREATE DATABASE FixIt;` (compte `sa`, administration uniquement — l'application utilise `fixit_app`).

### 2) MongoDB — keyfile + Replica Set + authentification

Le keyfile est le secret interne du Replica Set : **identique sur les 3 nœuds**, permissions `400`, jamais commité (`.gitignore`).

```powershell
# 1. Generer le keyfile dans mongo1 puis le copier sur les 3 noeuds
docker exec fixit-mongo1 sh -c "openssl rand -base64 756 > /data/db/mongo-keyfile && chmod 400 /data/db/mongo-keyfile && chown mongodb:mongodb /data/db/mongo-keyfile"
docker cp fixit-mongo1:/data/db/mongo-keyfile .\mongo-keyfile
docker cp .\mongo-keyfile fixit-mongo2:/data/db/mongo-keyfile
docker cp .\mongo-keyfile fixit-mongo3:/data/db/mongo-keyfile
docker exec fixit-mongo2 sh -c "chmod 400 /data/db/mongo-keyfile && chown mongodb:mongodb /data/db/mongo-keyfile"
docker exec fixit-mongo3 sh -c "chmod 400 /data/db/mongo-keyfile && chown mongodb:mongodb /data/db/mongo-keyfile"
attrib -R .\mongo-keyfile; Remove-Item .\mongo-keyfile -Force

# 2. Initialiser le Replica Set (une seule fois, sur mongo1)
docker exec -it fixit-mongo1 mongosh --eval 'rs.initiate({_id:"rs0",members:[{_id:0,host:"mongo1:27017"},{_id:1,host:"mongo2:27017"},{_id:2,host:"mongo3:27017"}]})'

# 3. Activer l'authentification : les services mongo* demarrent avec --auth --keyFile (voir docker-compose.yml)
docker compose up -d mongo1 mongo2 mongo3

# 4. Creer collections, index et utilisateurs (sur le PRIMARY actuel : verifier avec rs.status())
docker cp .\mongo_init.js fixit-mongo1:/tmp/mongo_init.js
docker exec fixit-mongo1 mongosh -u iliass -p "AdminFix2026!" --authenticationDatabase admin --file /tmp/mongo_init.js
```

Utilisateurs MongoDB (authSource `admin`) : `iliass` (root), `riham` (readWrite sur `fixit`), `oumnia` (read sur `fixit`).

Vérifier la réplication / tester le failover :

```javascript
rs.status().members.map(m => m.name + " -> " + m.stateStr)
// arreter le PRIMARY, un SECONDARY est elu, l'application continue d'ecrire
```

### 3) Neo4j

```powershell
docker cp .\neo4j_init.cypher fixit-neo4j:/tmp/neo4j_init.cypher
docker exec fixit-neo4j cypher-shell -u neo4j -p $env:NEO4J_PASSWORD -f /tmp/neo4j_init.cypher
```

Ou ouvrir Neo4j Desktop (`bolt://localhost:7687`, `neo4j` / mot de passe du `.env`) et exécuter le contenu de `neo4j_init.cypher` dans l'onglet Query.

## État actuel

- [x] Infrastructure Docker (SQL Server, MongoDB RS, Neo4j Enterprise)
- [x] SQL Server : 10 tables, rôles `fixit_app`/`fixit_ro`, données de test
- [x] MongoDB : authentification + keyfile, collections/index, failover testé
- [x] Neo4j : contraintes, rôles `fixit_writer`/`fixit_reader`, graphe de test
- [x] Cahier des charges web (fichier local, retiré du dépôt)
- [x] Backend Django (`backend/`) : API REST + JWT, connexion aux 3 bases
- [x] Interface web HTML/CSS/JavaScript (`frontend-web/`)

## Backend Django

```powershell
# Python 3.12 requis (voir backend/requirements.txt)
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
Copy-Item .env.example .env   # adapter les mots de passe (fixit_app, riham, fixit_writer_appli)
.\.venv\Scripts\python.exe backend\manage.py runserver 127.0.0.1:8000
```

API : `http://127.0.0.1:8000/api/docs/` (Swagger) — endpoints sous `/api/auth/`, `/api/catalog/`, `/api/professionals/`, `/api/bookings/`, `/api/payments/`, `/api/reviews/`, `/api/chat/`, `/api/recommendations/`.

Test bout-en-bout validé : inscription client/pro → réservation (SQL + MongoDB + Neo4j) → statuts acceptée/en cours/terminée → paiement → avis → chat → recommandations.

## Frontend web

```powershell
# Terminal 2 (dans frontend-web), backend deja lance sur 8000 :
py -m http.server 5500
# Puis ouvrir http://127.0.0.1:5500/
```

Pages : accueil, connexion/inscription, recherche de professionnels, détail + réservation, dashboard client/pro (statuts, paiement simulé, avis, chat, notifications, recommandations), admin. Voir `frontend-web/README.md`.

Notes techniques :
- Modèles `managed=False` (schéma créé par `schema.sql`) ; `fixit_app` n'a pas le droit `CREATE TABLE` — aucune migration Django n'est exécutée.
- MongoDB depuis Windows : connexion directe sur le PRIMARY (`MONGO_DIRECT_URI`, ports hôtes 27017/27018/27019), car les noms `mongo1/2/3` du Replica Set ne se résolvent pas sur l'hôte.
- Neo4j : le rôle writer a reçu `GRANT SET PROPERTY` (sinon `SET p.nom` est refusé).

## Sécurité

Aucun compte administrateur (`sa`, `root MongoDB`, `neo4j` admin) n'est utilisé par le code applicatif. Comptes dédiés à privilèges minimaux, secrets dans `.env` (non commité). Voir `.env.example`.
