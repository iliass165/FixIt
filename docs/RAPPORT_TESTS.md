# FixIt — Rapport de tests

Projet NoSQL et Big Data (4IIR) — architecture polyglotte SQL Server + MongoDB + Neo4j, backend Django, frontend HTML/CSS/JavaScript.

## 1. Environnement de test

- Docker Desktop : SQL Server 2022, MongoDB 7 Replica Set `rs0` (3 nœuds), Neo4j 5.26 Enterprise
- Python 3.12 + Django 5.0.9 + DRF 3.15.2
- Tests réalisés par appels HTTP directs à l'API (Python `urllib`) + vérifications dans les 3 bases

## 2. Tests fonctionnels (§13.1 du cahier)

| # | Test | Résultat |
|---|---|---|
| F1 | Inscription client (rôle + profil Client créé) | ✅ 201 |
| F2 | Inscription professionnel (profil Professionnel créé) | ✅ 201 |
| F3 | Connexion JWT (client, pro, admin) | ✅ 200 |
| F4 | Mot de passe incorrect refusé | ✅ 401 |
| F5 | `GET /api/auth/me/` avec token | ✅ 200 |
| F6 | Catalogue : 6 catégories, 12 services | ✅ 200 |
| F7 | Recherche pros par ville (`Rabat`, `Casablanca`, `Agadir`) | ✅ 200 |
| F8 | Recherche pros par catégorie + note minimale | ✅ 200 |
| F9 | Détail pro avec `profil_detail` MongoDB | ✅ 200 |
| F10 | Création réservation (client → pro lié au service) | ✅ 201 |
| F11 | Réservation refusée si pro ne propose pas le service | ✅ 400 |
| F12 | Transitions de statut : en_attente → acceptee → en_cours → terminee | ✅ 200 |
| F13 | Transition invalide refusée (ex. en_attente → terminee) | ✅ 400 |
| F14 | Paiement simulé (après acceptation) | ✅ 201 `paye` |
| F15 | Double paiement refusé | ✅ 400 |
| F16 | Avis après intervention terminée + note moyenne recalculée | ✅ 201 |
| F17 | Avis avant la fin refusé | ✅ 400 |
| F18 | Chat : envoi + lecture des messages (MongoDB) | ✅ 201 / 200 |
| F19 | Notifications créées à chaque changement de statut | ✅ 200 |
| F20 | Recommandations client (Neo4j, pros de la ville) | ✅ 200 |
| F21 | Pros similaires (Neo4j) | ✅ 200 |

## 3. Tests des bases de données (§13.2)

| # | Test | Résultat |
|---|---|---|
| B1 | SQL Server : 10 tables créées (`schema.sql`) | ✅ |
| B2 | Contrainte statut avec `refusee` appliquée (`migration_refusee.sql`) | ✅ |
| B3 | Jointure réservation + paiement + évaluation (SQL) | ✅ ligne cohérente |
| B4 | MongoDB : 7 collections + index créés (`mongo_init.js`) | ✅ |
| B5 | Document `demandes_detail` lié par `reservation_id` | ✅ |
| B6 | Agrégation/lecture profil détaillé dans la réponse API | ✅ |
| B7 | Neo4j : 4 contraintes d'unicité + graphe de démo | ✅ |
| B8 | Requête Cypher : client → service → catégorie | ✅ |
| B9 | Même réservation présente dans les 3 bases (test F10) | ✅ vérifié dans SSMS/Compass/Neo4j |

## 4. Tests de sécurité (§13.3)

| # | Test | Résultat |
|---|---|---|
| S1 | SQL Server : `fixit_app` ne peut pas `DELETE` | ✅ refusé (Msg 229) |
| S2 | SQL Server : `fixit_app` ne peut pas `CREATE TABLE` | ✅ refusé (262) |
| S3 | MongoDB : `oumnia` (lecture seule) ne peut pas écrire | ✅ `Unauthorized` |
| S4 | MongoDB : `riham` peut lire/écrire dans `fixit` | ✅ |
| S5 | Neo4j : `fixit_reader` ne peut pas créer de nœud | ✅ refusé |
| S6 | Neo4j : `fixit_writer_appli` peut écrire le graphe | ✅ |
| S7 | API : un client ne peut pas accepter une réservation | ✅ 403 |
| S8 | API : accès aux réservations d'autrui refusé | ✅ 403 |
| S9 | API : `GET /api/auth/admin/users/` réservé à l'admin | ✅ 403 pour client |
| S10 | API : création de catégorie réservée à l'admin | ✅ 403 pour client |
| S11 | Admin : création de catégorie | ✅ 201 |
| S12 | Suppression physique refusée proprement (RBAC, pas de 500) | ✅ 405 |
| S13 | Secrets dans `.env` (ignoré par Git), `.env.example` commité | ✅ |

## 5. Tests de disponibilité (§13.4)

| # | Test | Résultat |
|---|---|---|
| D1 | Replica Set MongoDB : 1 PRIMARY + 2 SECONDARY | ✅ `rs.status()` |
| D2 | Arrêt du PRIMARY (`docker compose stop mongo1`) → élection | ✅ nouveau PRIMARY élu |
| D3 | Écriture pendant le failover (nouveau PRIMARY) | ✅ document écrit |
| D4 | Redémarrage de l'ancien PRIMARY → revient SECONDARY, données présentes | ✅ |
| D5 | SQL Server / Neo4j : **instance unique** (pas de clustering en dev) | ⚠️ limite documentée |

## 6. Tests frontend

| # | Test | Résultat |
|---|---|---|
| W1 | Les 7 pages répondent en 200 (serveur statique) | ✅ |
| W2 | CORS entre le frontend (5500) et l'API (8000) | ✅ `Access-Control-Allow-Origin: *` |
| W3 | Connexion depuis la page login (comptes démo) | ✅ |
| W4 | Thème sans bleu (orange/violet) | ✅ vérifié dans le CSS |

## 7. Limites connues

1. **Haute disponibilité démontrée uniquement pour MongoDB** — SQL Server (réplication transactionnelle) et Neo4j (cluster causal) n'ont pas été déployés : machines/licences supplémentaires nécessaires, à présenter comme limite et perspective.
2. **Synchronisation inter-bases applicative** (pas de transaction distribuée) : si MongoDB/Neo4j est indisponible pendant une réservation, la ligne SQL reste valide et la resynchronisation est rejouable (upsert Mongo / `MERGE` Neo4j).
3. **Chat en polling** (actualisation à l'envoi/à l'ouverture) — WebSocket = perspective.
4. **Paiement simulé** (aucune carte réelle) — suffisant pour la démonstration métier.
5. **Mots de passe des scripts de démo** = ceux du `.env` local — à changer avant tout déploiement réel.
