USE FixIt;
GO

-- Execution : remplacer les mots de passe ci-dessous par ceux du .env (SQL_FIXIT_APP_PASSWORD / SQL_FIXIT_RO_PASSWORD)
CREATE LOGIN fixit_app WITH PASSWORD = 'AppliFix2026!';
CREATE LOGIN fixit_ro WITH PASSWORD = 'LectureFix2026!';
GO

CREATE USER fixit_app FOR LOGIN fixit_app;
CREATE USER fixit_ro FOR LOGIN fixit_ro;
GO

GRANT SELECT, INSERT, UPDATE ON Utilisateur TO fixit_app;
GRANT SELECT, INSERT, UPDATE ON Client TO fixit_app;
GRANT SELECT, INSERT, UPDATE ON Professionnel TO fixit_app;
GRANT SELECT, INSERT, UPDATE ON CategorieService TO fixit_app;
GRANT SELECT, INSERT, UPDATE ON Service TO fixit_app;
GRANT SELECT, INSERT, UPDATE ON ProfessionnelService TO fixit_app;
GRANT SELECT, INSERT, UPDATE ON Disponibilite TO fixit_app;
GRANT SELECT, INSERT, UPDATE ON Reservation TO fixit_app;
GRANT SELECT, INSERT, UPDATE ON Paiement TO fixit_app;
GRANT SELECT, INSERT, UPDATE ON Evaluation TO fixit_app;
GO

GRANT SELECT ON Utilisateur TO fixit_ro;
GRANT SELECT ON Client TO fixit_ro;
GRANT SELECT ON Professionnel TO fixit_ro;
GRANT SELECT ON CategorieService TO fixit_ro;
GRANT SELECT ON Service TO fixit_ro;
GRANT SELECT ON ProfessionnelService TO fixit_ro;
GRANT SELECT ON Disponibilite TO fixit_ro;
GRANT SELECT ON Reservation TO fixit_ro;
GRANT SELECT ON Paiement TO fixit_ro;
GRANT SELECT ON Evaluation TO fixit_ro;
GO