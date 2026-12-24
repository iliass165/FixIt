USE FixIt;
GO

INSERT INTO Reservation
    (client_id, professionnel_id, service_id, statut, date_souhaitee, heure_souhaitee, adresse_intervention, prix_estime)
VALUES
    (1, 1, 1, 'terminee', '2026-12-24', '10:00:00', 'Agdal, Rabat', 180.00);
DECLARE @reservationId INT = CAST(SCOPE_IDENTITY() AS INT);

INSERT INTO Paiement
    (reservation_id, montant, methode, statut, date_paiement)
VALUES
    (@reservationId, 180.00, 'especes', 'paye', '2026-12-24 11:00:00');

INSERT INTO Evaluation
    (reservation_id, client_id, professionnel_id, note, commentaire)
VALUES
    (@reservationId, 1, 1, 5, 'Travail propre et rapide.');

SELECT @reservationId AS reservation_id;