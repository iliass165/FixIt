# FixIt — Répartition des tâches (groupe de 3)

> À compléter avec les noms exacts des 3 membres avant la remise. Chaque membre doit pouvoir expliquer en soutenance le code qu'il a produit (revues croisées sur GitHub).

## Rôles

| Membre | Responsabilité principale | Périmètre |
|---|---|---|
| **Membre 1 — Iliass RERHAIB** (coordinateur) | Coordination, GitHub, intégration | Dépôt, Docker Compose, backend Django (API, JWT), synchronisation 3 bases, frontend web |
| **Membre 2 — Riham** | MongoDB | Replica Set, authentification + keyfile, collections/index (`mongo_init.js`), `mongo_service.py`, documents de démo, tests RBAC Mongo |
| **Membre 3 — Oumnia** | Neo4j + SQL Server | Schéma SQL + rôles (`schema.sql`, `roles.sql`), graphe Neo4j (`neo4j_init.cypher`), requêtes Cypher de recommandation, tests RBAC SQL/Neo4j |

## Contributions traçables (GitHub)

| Tâche | Membre | Preuve |
|---|---|---|
| Dépôt public + invitations collaborateurs | Iliass | `github.com/iliass165/FixIt` |
| Infrastructure Docker (3 bases) | Iliass | `docker-compose.yml` |
| Schéma SQL Server + RBAC | Oumnia | `schema.sql`, `roles.sql`, `migration_refusee.sql` |
| MongoDB Replica Set + init | Riham | `mongo_init.js`, README (keyfile) |
| Neo4j Enterprise + RBAC + graphe | Oumnia | `neo4j_init.cypher` |
| Backend Django (8 apps + services) | Iliass (+ relecture Riham/Oumnia) | `backend/` |
| Frontend web HTML/CSS/JS | Iliass (+ Riham/Oumnia : tests/pages) | `frontend-web/` |
| Données de démo élargies (6 cat., 12 services, 8 pros) | Les 3 | `backend` seed + scripts |
| Administration (users/catégories/services) | Iliass | `backend/accounts`, `backend/catalog`, `admin.html` |
| Tests + rapport | Les 3 | `docs/RAPPORT_TESTS.md` |
| Documentation + présentation + vidéo | Les 3 | `docs/`, slides, vidéo J-7 |

## Règles de travail

- Une branche par tâche (`feat/<membre>-<tâche>`), Pull Request relue par un autre membre avant merge sur `main`.
- Commits réguliers pour chaque membre (historique GitHub = preuve de participation).
- Réunion hebdomadaire avec compte-rendu dans `docs/reunions/`.
