USE FixIt;
GO

INSERT INTO Utilisateur (nom, email, mot_de_passe, telephone, role, ville)
VALUES ('Iliass Client', 'iliass.client@fixit.local', 'DemoFix2026!', '0600000001', 'client', 'Rabat');
DECLARE @clientUser INT = CAST(SCOPE_IDENTITY() AS INT);

INSERT INTO Utilisateur (nom, email, mot_de_passe, telephone, role, ville)
VALUES ('Yassine', 'iliass.pro@fixit.local', 'DemoFix2026!', '0600000002', 'professionnel', 'Rabat');
DECLARE @proUser INT = CAST(SCOPE_IDENTITY() AS INT);

INSERT INTO Client (utilisateur_id, adresse)
VALUES (@clientUser, 'Agdal, Rabat');
DECLARE @clientId INT = CAST(SCOPE_IDENTITY() AS INT);

INSERT INTO Professionnel (utilisateur_id, tarif_horaire, annees_experience, rayon_intervention_km, note_moyenne, nb_avis, disponible)
VALUES (@proUser, 150.00, 8, 15, 4.90, 12, 1);
DECLARE @proId INT = CAST(SCOPE_IDENTITY() AS INT);

INSERT INTO CategorieService (nom, icone, description)
VALUES ('Plomberie', 'wrench', 'Travaux de plomberie');
DECLARE @catId INT = CAST(SCOPE_IDENTITY() AS INT);

INSERT INTO Service (categorie_id, nom, prix_base, duree_estimee_minutes)
VALUES (@catId, 'Depannage fuite', 200.00, 60);
DECLARE @serviceId INT = CAST(SCOPE_IDENTITY() AS INT);

INSERT INTO ProfessionnelService (professionnel_id, service_id, tarif_specifique)
VALUES (@proId, @serviceId, 180.00);

INSERT INTO Disponibilite (professionnel_id, date, heure_debut, heure_fin, est_libre)
VALUES (@proId, '2026-12-25', '09:00:00', '12:00:00', 1);

SELECT @clientId AS client_id, @proId AS professionnel_id, @serviceId AS service_id;