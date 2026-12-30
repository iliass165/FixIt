# CAHIER DES CHARGES
## Projet FixIt – Plateforme web de mise en relation entre clients et professionnels

**Module :** NoSQL et Big Data  
**Année universitaire :** 2026/2027  
**Filière :** 4ème année – Ingénierie Informatique et Réseaux  
**Type de projet :** Application web avec architecture polyglotte  
**Équipe :** 3 membres

---

# 1. Présentation générale du projet

## 1.1. Contexte

Dans la vie quotidienne, les particuliers rencontrent souvent des difficultés pour trouver rapidement des professionnels qualifiés capables de réaliser des travaux de réparation ou des prestations de service à domicile.

La recherche d'un plombier, d'un électricien, d'un menuisier ou d'un peintre repose généralement sur les recommandations personnelles ou sur des recherches dispersées.

Cette situation peut entraîner une perte de temps, un manque de transparence concernant les tarifs et des difficultés dans le suivi des interventions.

Pour répondre à cette problématique, nous proposons **FixIt**, une plateforme web permettant de mettre en relation les clients avec des professionnels proposant différents services.

Le projet repose sur une architecture polyglotte combinant une base de données relationnelle et deux bases de données NoSQL complémentaires.

## 1.2. Problématique

Comment faciliter la recherche et la réservation de professionnels de services à domicile tout en assurant une gestion efficace des données structurées, des échanges entre utilisateurs et des relations nécessaires aux recommandations ?

## 1.3. Solution proposée

FixIt est une plateforme web accessible depuis un navigateur qui permet :

- Aux clients de rechercher des professionnels selon leurs besoins.
- Aux professionnels de présenter leurs services et de gérer leurs demandes.
- Aux utilisateurs d'échanger à travers une messagerie.
- Aux clients de réserver des prestations et de suivre leur état.
- Aux clients de consulter les avis et les évaluations.
- Au système de proposer des professionnels selon les besoins et les relations entre les utilisateurs, les services et les zones géographiques.

L'interface web est responsive : elle s'adapte à l'ordinateur, à la tablette et au téléphone via le navigateur.

---

# 2. Objectifs du projet

## 2.1. Objectif général

Concevoir et développer une plateforme web de mise en relation entre clients et professionnels, en exploitant une architecture polyglotte basée sur SQL Server, MongoDB et Neo4j.

## 2.2. Objectifs spécifiques

- Développer une interface web ergonomique et responsive, utilisable depuis un navigateur.
- Mettre en place un backend permettant de gérer la logique métier.
- Intégrer trois systèmes de gestion de données complémentaires.
- Exploiter les bases relationnelles et NoSQL selon la nature des données.
- Mettre en place une gestion sécurisée des utilisateurs et des permissions.
- Assurer la cohérence et la synchronisation des données entre les systèmes concernés.
- Mettre en place des mécanismes de réplication et tester la disponibilité des bases de données.
- Réaliser des requêtes avancées adaptées à chaque système de stockage.

---

# 3. Périmètre fonctionnel

L'application comporte trois espaces web principaux : client, professionnel et administrateur.

## 3.1. Espace Client

Le client peut :

- Créer un compte et se connecter.
- Modifier ses informations personnelles.
- Consulter les catégories de services disponibles.
- Rechercher des professionnels par catégorie et par ville.
- Consulter les profils des professionnels.
- Visualiser les tarifs, l'expérience et les services proposés.
- Envoyer une demande de réservation.
- Consulter l'état de ses réservations.
- Échanger avec les professionnels via la messagerie.
- Consulter les notifications.
- Évaluer un professionnel après une intervention terminée.
- Consulter les recommandations de professionnels.

## 3.2. Espace Professionnel

Le professionnel peut :

- Créer un compte et se connecter.
- Compléter et modifier son profil professionnel.
- Ajouter les services qu'il propose.
- Définir ses tarifs et son expérience.
- Indiquer sa ville et son rayon d'intervention.
- Consulter les demandes de réservation reçues.
- Accepter ou refuser une réservation.
- Mettre à jour l'état d'une intervention.
- Communiquer avec les clients.
- Consulter les avis et les évaluations reçus.

## 3.3. Espace Administrateur

L'administrateur assure la gestion générale de la plateforme.

Il peut :

- Consulter la liste des utilisateurs.
- Gérer les comptes clients et professionnels.
- Activer ou désactiver un compte.
- Gérer les catégories de services.
- Consulter les réservations et les interventions.
- Contrôler les avis et les signalements.
- Consulter des statistiques générales sur l'activité de la plateforme.

---

# 4. Architecture technique

## 4.1. Architecture générale

L'application suit une architecture en trois couches :

1. **Frontend web :** interface HTML/CSS/JavaScript affichée dans le navigateur et consommation de l'API REST.
2. **Backend :** traitement des requêtes, authentification, logique métier et communication avec les bases de données.
3. **Couche de persistance :** stockage des informations dans les trois systèmes de bases de données.

Architecture proposée :
   
Interface web (HTML/CSS/JavaScript)  
↓ API REST (JSON + JWT)  
Backend Django REST Framework  
↓  
Couche d'accès aux données  
↓  
SQL Server + MongoDB + Neo4j

Le navigateur n'accède jamais directement aux bases de données : toutes les communications passent par le backend Django.

## 4.2. Technologies utilisées

| Composant | Technologie |
|---|---|
| Frontend web | HTML, CSS, JavaScript |
| Backend | Python |
| Framework backend | Django |
| API | Django REST Framework |
| Base relationnelle | SQL Server |
| Base documentaire | MongoDB |
| Base orientée graphe | Neo4j |
| Conteneurisation | Docker et Docker Compose |
| Communication | API REST |
| Tests API | Postman |
| Gestion de versions | Git et GitHub |

---

# 5. Architecture polyglotte et répartition des données

Le projet utilise trois systèmes de gestion de bases de données. Chaque système est choisi selon la nature des données et les opérations à effectuer.

## 5.1. SQL Server – Base de données relationnelle

SQL Server constitue le système principal pour les données métier structurées et transactionnelles.

### Données stockées

- Utilisateurs.
- Clients.
- Professionnels.
- Catégories de services.
- Services.
- Associations entre professionnels et services.
- Disponibilités.
- Réservations.
- Paiements.
- Évaluations.

### Exemples de tables

- Utilisateur
- Client
- Professionnel
- CategorieService
- Service
- ProfessionnelService
- Disponibilite
- Reservation
- Paiement
- Evaluation

### Justification du choix

SQL Server est adapté aux données structurées qui nécessitent des relations entre les tables, des contraintes d'intégrité et des transactions fiables.

Il permet notamment de garantir la cohérence des opérations de réservation.

## 5.2. MongoDB – Base de données documentaire

MongoDB sera utilisé pour les données semi-structurées et évolutives.

### Collections proposées

**Conversations :**
- Identifiant de la conversation.
- Identifiant de la réservation associée.
- Participants.
- Date de création.

**Messages :**
- Identifiant du message.
- Identifiant de la conversation.
- Expéditeur.
- Contenu.
- Date d'envoi.
- État de lecture.

**Avis :**
- Identifiant de l'avis.
- Identifiant du client.
- Identifiant du professionnel.
- Note.
- Commentaire.
- Date de publication.

**Notifications :**
- Identifiant de l'utilisateur.
- Type de notification.
- Contenu.
- Date de création.
- État de lecture.

### Justification du choix

MongoDB permet de stocker des documents flexibles et de gérer efficacement des informations dont la structure peut évoluer, notamment les conversations, les messages et les notifications.

Il permet également d'effectuer des agrégations pour calculer les notes moyennes des professionnels.

## 5.3. Neo4j – Base de données orientée graphe

Neo4j sera utilisé pour représenter les relations entre les clients, les professionnels, les services et les villes.

### Nœuds proposés

- Client
- Professionnel
- Service
- Catégorie
- Ville

### Relations proposées

- CLIENT_DEMANDE_SERVICE
- PROFESSIONNEL_PROPOSE_SERVICE
- PROFESSIONNEL_SITUE_A
- CLIENT_FAVORISE_PROFESSIONNEL
- CLIENT_RESERVE_PROFESSIONNEL

### Justification du choix

Neo4j permet d'exploiter les relations entre les entités et de réaliser des requêtes de parcours de graphe.

Il sera utilisé pour développer un système de recommandation de professionnels selon les services recherchés, les villes et les préférences des clients.

---

# 6. Fonctionnalités techniques principales

## 6.1. Authentification et gestion des rôles

Le système doit permettre :

- L'inscription des utilisateurs.
- La connexion sécurisée.
- La gestion des sessions ou des jetons d'authentification.
- La distinction entre les rôles client, professionnel et administrateur.
- La protection des API selon les permissions.
- La modification et la désactivation des comptes.

## 6.2. Gestion des services

Le système doit permettre :

- L'ajout de services par les professionnels.
- La modification des informations des services.
- La consultation des catégories.
- La recherche de professionnels selon le type de prestation.

## 6.3. Gestion des réservations

Le système doit permettre :

- La création d'une réservation.
- La consultation des réservations.
- L'acceptation ou le refus d'une demande.
- La modification du statut d'une réservation.
- Le suivi de l'intervention.

Les statuts proposés sont :

- En attente.
- Acceptée.
- Refusée.
- En cours.
- Terminée.
- Annulée.

## 6.4. Messagerie

La messagerie permet aux clients et aux professionnels de communiquer à propos d'une prestation.

Les conversations et les messages seront enregistrés dans MongoDB.

## 6.5. Système de recommandation

Le système utilise Neo4j pour identifier les professionnels correspondant aux besoins du client.

Les critères peuvent inclure :

- Le type de service recherché.
- La ville.
- Les relations entre les clients et les professionnels.
- Les professionnels déjà favoris ou réservés.

## 6.6. Évaluation des professionnels

Après une intervention terminée, le client peut laisser une note et un commentaire.

Les avis sont enregistrés dans MongoDB et peuvent être exploités pour calculer les évaluations moyennes des professionnels.

---

# 7. Communication et synchronisation entre les bases de données

Le backend Django constitue le point central de communication avec les trois systèmes.

Chaque base possède une responsabilité précise :

- SQL Server : données métier principales.
- MongoDB : données documentaires.
- Neo4j : relations et recommandations.

Les identifiants des utilisateurs, professionnels et réservations seront conservés comme références entre les systèmes.

### Exemple de scénario métier

Lorsqu'un client effectue une réservation :

1. Le backend enregistre la réservation dans SQL Server.
2. Le backend peut mettre à jour les relations pertinentes dans Neo4j.
3. Une conversation peut être créée dans MongoDB afin de permettre au client et au professionnel de communiquer.
4. Les notifications peuvent être enregistrées dans MongoDB.

La synchronisation devra gérer les éventuelles erreurs. Une stratégie de type Transactional Outbox pourra être utilisée pour conserver les événements à traiter et permettre leur reprise.

Les opérations impliquant plusieurs bases ne seront pas considérées comme une transaction distribuée atomique.

---

# 8. Sécurité et gestion des accès

La sécurité constitue un aspect important du projet.

## 8.1. Sécurité des bases de données

Chaque système disposera d'un compte applicatif dédié.

- SQL Server : création d'un login, d'un utilisateur et de rôles avec des privilèges limités.
- MongoDB : création d'un utilisateur applicatif avec des droits limités à la base FixIt.
- Neo4j : utilisation d'un compte applicatif avec les permissions nécessaires selon l'édition utilisée.

Les comptes administrateurs des bases ne seront pas utilisés directement par l'application.

## 8.2. Sécurité du backend

- Authentification sécurisée.
- Vérification des permissions.
- Protection des routes API.
- Validation des données reçues.
- Protection des informations sensibles.
- Stockage des secrets dans des variables d'environnement.
- Exclusion du fichier `.env` du dépôt Git.

## 8.3. Gestion des rôles

Chaque utilisateur doit accéder uniquement aux fonctionnalités autorisées par son rôle.

---

# 9. Disponibilité, réplication et haute disponibilité

Le projet doit démontrer les mécanismes de réplication et de disponibilité des systèmes de persistance.

## 9.1. MongoDB

Mise en place d'un Replica Set avec plusieurs membres.

Objectifs :

- Comprendre le rôle du Primary et des Secondary.
- Vérifier la réplication des données.
- Observer l'élection d'un nouveau Primary.
- Tester le comportement de l'application après une panne du nœud principal.

## 9.2. SQL Server

Étudier et mettre en place un mécanisme de disponibilité compatible avec l'édition et l'environnement utilisés, par exemple une solution de réplication ou de journalisation adaptée.

## 9.3. Neo4j

Étudier les possibilités de réplication ou de clustering selon l'édition disponible et l'environnement choisi.

Les mécanismes effectivement configurés et testés seront documentés et présentés lors de la démonstration.

---

# 10. Exigences non fonctionnelles

| Exigence | Description |
|---|---|
| Ergonomie | Interface web claire et intuitive |
| Performance | Temps de réponse raisonnable des API |
| Sécurité | Authentification et contrôle des accès |
| Disponibilité | Gestion des pannes et mécanismes de réplication |
| Maintenabilité | Code organisé en modules |
| Évolutivité | Possibilité d'ajouter de nouvelles fonctionnalités |
| Intégrité | Cohérence des données métier |
| Compatibilité | Navigateurs web modernes et affichage responsive |

---

# 11. Organisation du développement

Le développement sera réparti entre trois membres.

| Membre | Responsabilités principales |
|---|---|
| Membre 1 | SQL Server : conception, requêtes, transactions et sécurité |
| Membre 2 | MongoDB : collections, agrégations, index et réplication |
| Membre 3 | Neo4j : modélisation du graphe, requêtes Cypher et recommandations |

Le backend Django, l'intégration des trois bases et le frontend web seront développés de manière collaborative. Chaque membre devra maîtriser l'architecture globale du projet.

---

# 12. Planification prévisionnelle

| Phase | Travail à réaliser |
|---|---|
| Phase 1 | Analyse du besoin et définition des fonctionnalités |
| Phase 2 | Vérification et préparation de l'infrastructure |
| Phase 3 | Conception des structures des trois bases |
| Phase 4 | Développement du backend Django |
| Phase 5 | Intégration SQL Server, MongoDB et Neo4j |
| Phase 6 | Développement de l'interface web HTML/CSS/JavaScript |
| Phase 7 | Intégration frontend web / backend Django |
| Phase 8 | Synchronisation et sécurité |
| Phase 9 | Réplication et tests de disponibilité |
| Phase 10 | Tests fonctionnels et correction des anomalies |
| Phase 11 | Préparation de la présentation et de la démonstration |

---

# 13. Tests et validation

Les tests doivent vérifier le bon fonctionnement de l'application et de son architecture.

## 13.1. Tests fonctionnels

- Inscription et connexion.
- Gestion des profils.
- Recherche de professionnels.
- Création et gestion des réservations.
- Envoi et consultation des messages.
- Publication des avis.
- Consultation des recommandations.

## 13.2. Tests des bases de données

- Insertion, modification et suppression des données.
- Exécution de requêtes SQL.
- Exécution d'agrégations MongoDB.
- Exécution de requêtes Cypher.
- Vérification des relations entre les données.

## 13.3. Tests de sécurité

- Vérification des permissions.
- Tentative d'accès à une fonctionnalité non autorisée.
- Vérification des comptes applicatifs.
- Vérification de la protection des informations sensibles.

## 13.4. Tests de disponibilité

- Vérification de la réplication.
- Arrêt d'un nœud lorsque cela est supporté.
- Observation du comportement du système.
- Vérification de la reprise après incident.

---

# 14. Livrables attendus

Les livrables du projet sont :

1. Code source complet du backend Django.
2. Code source de l'interface web HTML/CSS/JavaScript.
3. Scripts de création et d'initialisation SQL Server.
4. Scripts de configuration et d'initialisation MongoDB.
5. Scripts de création du graphe Neo4j.
6. Fichiers Docker et configurations nécessaires.
7. Documentation technique de l'architecture.
8. Documentation des mécanismes de sécurité et de réplication.
9. Présentation PowerPoint ou PDF.
10. Vidéo de démonstration technique.

---

# 15. Critères de réussite

Le projet sera considéré comme fonctionnel lorsque :

- L'interface web permet aux utilisateurs de se connecter et d'utiliser leurs espaces respectifs.
- Le backend communique correctement avec les trois bases de données.
- Chaque base est utilisée pour les fonctionnalités correspondant à son modèle de données.
- Les scénarios métier impliquant plusieurs systèmes fonctionnent correctement.
- Les rôles et permissions sont correctement appliqués.
- Les mécanismes de réplication prévus sont opérationnels et démontrables.
- Les tests fonctionnels, de sécurité et de disponibilité sont réalisés.
- Une démonstration complète permet de présenter les fonctionnalités et l'architecture.

---

# Conclusion

Le projet FixIt vise à développer une plateforme web de mise en relation entre clients et professionnels, en s'appuyant sur une architecture polyglotte combinant SQL Server, MongoDB et Neo4j.

L'utilisation de ces trois systèmes permet de répondre à différents besoins : gestion des données transactionnelles, stockage documentaire et exploitation des relations sous forme de graphe.

Au-delà de la réalisation d'une application fonctionnelle, ce projet permettra de mettre en pratique les concepts fondamentaux du NoSQL et du Big Data, notamment la complémentarité des modèles de données, la sécurité, la synchronisation et la disponibilité des systèmes de persistance.
