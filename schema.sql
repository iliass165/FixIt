USE FixIt;
GO

CREATE TABLE Utilisateur (
    id INT IDENTITY(1,1) PRIMARY KEY,
    nom NVARCHAR(100) NOT NULL,
    email NVARCHAR(150) NOT NULL UNIQUE,
    mot_de_passe NVARCHAR(255) NOT NULL,
    telephone NVARCHAR(30) NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('client','professionnel','admin')),
    ville NVARCHAR(80) NULL,
    date_creation DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    actif BIT NOT NULL DEFAULT 1
);
GO

CREATE TABLE Client (
    id INT IDENTITY(1,1) PRIMARY KEY,
    utilisateur_id INT NOT NULL UNIQUE
        FOREIGN KEY REFERENCES Utilisateur(id) ON DELETE CASCADE,
    adresse NVARCHAR(200) NULL,
    photo NVARCHAR(MAX) NULL
);
GO

CREATE TABLE Professionnel (
    id INT IDENTITY(1,1) PRIMARY KEY,
    utilisateur_id INT NOT NULL UNIQUE
        FOREIGN KEY REFERENCES Utilisateur(id) ON DELETE CASCADE,
    tarif_horaire DECIMAL(10,2) NOT NULL,
    annees_experience INT NOT NULL DEFAULT 0,
    rayon_intervention_km INT NULL,
    note_moyenne DECIMAL(3,2) NOT NULL DEFAULT 0,
    nb_avis INT NOT NULL DEFAULT 0,
    disponible BIT NOT NULL DEFAULT 1
);
GO

CREATE TABLE CategorieService (
    id INT IDENTITY(1,1) PRIMARY KEY,
    nom NVARCHAR(100) NOT NULL UNIQUE,
    icone NVARCHAR(100) NULL,
    description NVARCHAR(MAX) NULL
);
GO

CREATE TABLE Service (
    id INT IDENTITY(1,1) PRIMARY KEY,
    categorie_id INT NOT NULL
        FOREIGN KEY REFERENCES CategorieService(id),
    nom NVARCHAR(150) NOT NULL,
    prix_base DECIMAL(10,2) NOT NULL,
    duree_estimee_minutes INT NOT NULL DEFAULT 60
);
GO

CREATE TABLE ProfessionnelService (
    professionnel_id INT NOT NULL
        FOREIGN KEY REFERENCES Professionnel(id),
    service_id INT NOT NULL
        FOREIGN KEY REFERENCES Service(id),
    tarif_specifique DECIMAL(10,2) NULL,
    PRIMARY KEY (professionnel_id, service_id)
);
GO

CREATE TABLE Disponibilite (
    id INT IDENTITY(1,1) PRIMARY KEY,
    professionnel_id INT NOT NULL
        FOREIGN KEY REFERENCES Professionnel(id),
    date DATE NOT NULL,
    heure_debut TIME NOT NULL,
    heure_fin TIME NOT NULL,
    est_libre BIT NOT NULL DEFAULT 1
);
GO

CREATE TABLE Reservation (
    id INT IDENTITY(1,1) PRIMARY KEY,
    client_id INT NOT NULL
        FOREIGN KEY REFERENCES Client(id),
    professionnel_id INT NOT NULL
        FOREIGN KEY REFERENCES Professionnel(id),
    service_id INT NOT NULL
        FOREIGN KEY REFERENCES Service(id),
    statut VARCHAR(20) NOT NULL DEFAULT 'en_attente'
        CHECK (statut IN ('en_attente','acceptee','refusee','en_cours','terminee','annulee')),
    date_souhaitee DATE NOT NULL,
    heure_souhaitee TIME NOT NULL,
    adresse_intervention NVARCHAR(200) NULL,
    prix_estime DECIMAL(10,2) NULL,
    date_creation DATETIME2 NOT NULL DEFAULT SYSDATETIME()
);
GO

CREATE TABLE Paiement (
    id INT IDENTITY(1,1) PRIMARY KEY,
    reservation_id INT NOT NULL UNIQUE
        FOREIGN KEY REFERENCES Reservation(id),
    montant DECIMAL(10,2) NOT NULL,
    methode VARCHAR(30) NOT NULL,
    statut VARCHAR(20) NOT NULL DEFAULT 'en_attente',
    date_paiement DATETIME2 NULL
);
GO

CREATE TABLE Evaluation (
    id INT IDENTITY(1,1) PRIMARY KEY,
    reservation_id INT NOT NULL UNIQUE
        FOREIGN KEY REFERENCES Reservation(id),
    client_id INT NOT NULL
        FOREIGN KEY REFERENCES Client(id),
    professionnel_id INT NOT NULL
        FOREIGN KEY REFERENCES Professionnel(id),
    note INT NOT NULL CHECK (note BETWEEN 1 AND 5),
    commentaire NVARCHAR(MAX) NULL,
    date_evaluation DATETIME2 NOT NULL DEFAULT SYSDATETIME()
);
GO