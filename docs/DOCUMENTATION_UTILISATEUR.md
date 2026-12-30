# FixIt — Documentation utilisateur

FixIt met en relation des clients avec des professionnels (plomberie, électricité, peinture, nettoyage, informatique, climatisation) pour des interventions à domicile.

## 1. Démarrer

1. Lance le backend et le site (voir README racine) : **http://127.0.0.1:5500/**
2. Crée un compte (Inscription) ou utilise un compte de démo.

### Comptes de démonstration

| Rôle | Email | Mot de passe |
|---|---|---|
| Client | `iliass.client@fixit.local` | `Client2026!` |
| Professionnel | `iliass.pro@fixit.local` | `Pro2026!` |
| Administrateur | `admin@fixit.local` | `Admin2026!` |

## 2. Côté client

1. **Page d'accueil** : choisis une catégorie (plomberie, électricité…) ou pars directement des professionnels recommandés.
2. **Recherche** (`professionals.html`) : filtre par catégorie, ville (Rabat, Casablanca, Agadir…) et note minimale.
3. **Profil du professionnel** : tarifs, services proposés, expérience, avis, compétences. En bas : des professionnels similaires (recommandations).
4. **Réserver** : clique sur « Réserver », choisis le service, la date et l'heure, décris le problème (ex. « fuite sous l'évier ») et l'accès au logement, puis confirme.
5. **Suivi** (`dashboard.html`) : suis le statut de ta réservation — *En attente → Acceptée → En cours → Terminée* (ou refusée/annulée).
6. **Messages** : bouton « Messages » sur la réservation pour discuter avec le professionnel.
7. **Paiement** : paiement simulé dès que la réservation est acceptée (bouton « Payer »).
8. **Avis** : après l'intervention terminée, laisse une note de 1 à 5 étoiles et un commentaire.
9. **Notifications** : en haut du dashboard, reçois un message à chaque changement de statut.

## 3. Côté professionnel

1. Inscris-toi avec le rôle **Professionnel** (tarif horaire + années d'expérience).
2. Dans le dashboard, « Demandes reçues » liste les réservations adressées à toi.
3. **Accepter / Refuser** une demande en attente.
4. Quand tu interviens : **Démarrer**, puis **Terminer** à la fin.
5. **Messages** : réponds au client depuis la conversation liée à la réservation.
6. Tes avis reçus mettent à jour ta note moyenne affichée publiquement.

## 4. Côté administrateur

Page `admin.html` (compte admin uniquement) :

- Statistiques générales (réservations, utilisateurs, professionnels, catégories, services)
- Liste des utilisateurs : **activer / désactiver** un compte
- Gestion des catégories et des services (ajout ; la suppression physique est bloquée par la sécurité SQL)
- Vue globale de toutes les réservations

## 5. Gestion des erreurs

- Backend éteint → message « Backend Django injoignable » avec la commande à lancer.
- Session expirée (token > 12 h) → retour automatique à la connexion.
- Avis impossible avant la fin de l'intervention, double paiement refusé, etc. : messages explicites à l'écran.
