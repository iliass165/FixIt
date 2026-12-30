-- FixIt - Migration : statut 'refusee' pour Reservation (cahier des charges §6.3)
-- Execution : docker exec fixit-sqlserver /opt/mssql-tools18/bin/sqlcmd -S localhost -U sa -P $env:MSSQL_SA_PASSWORD -C -d FixIt -i /tmp/migration_refusee.sql

USE FixIt;
GO

DECLARE @constraintName NVARCHAR(128);
SELECT @constraintName = name
FROM sys.check_constraints
WHERE parent_object_id = OBJECT_ID('Reservation')
  AND definition LIKE '%en_attente%';

IF @constraintName IS NOT NULL
BEGIN
    DECLARE @sql NVARCHAR(MAX) =
        'ALTER TABLE Reservation DROP CONSTRAINT ' + QUOTENAME(@constraintName);
    EXEC sp_executesql @sql;
END

ALTER TABLE Reservation
ADD CONSTRAINT CHK_Reservation_statut
CHECK (statut IN ('en_attente','acceptee','refusee','en_cours','terminee','annulee'));
GO

SELECT definition
FROM sys.check_constraints
WHERE parent_object_id = OBJECT_ID('Reservation');
