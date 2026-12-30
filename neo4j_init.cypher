// FixIt - Initialisation Neo4j (graphe)
// Execution (Neo4j Desktop > Query ou cypher-shell en admin neo4j) :
//   docker exec -i fixit-neo4j cypher-shell -u neo4j -p "FixitNeo2026!" -f neo4j_init.cypher
// Les mots de passe doivent etre adaptes depuis .env.

// --- Contraintes d'unicite ---
CREATE CONSTRAINT client_id_unique IF NOT EXISTS FOR (c:Client) REQUIRE c.id IS UNIQUE;
CREATE CONSTRAINT pro_id_unique IF NOT EXISTS FOR (p:Professionnel) REQUIRE p.id IS UNIQUE;
CREATE CONSTRAINT service_id_unique IF NOT EXISTS FOR (s:Service) REQUIRE s.id IS UNIQUE;
CREATE CONSTRAINT categorie_id_unique IF NOT EXISTS FOR (c:Categorie) REQUIRE c.id IS UNIQUE;
CREATE CONSTRAINT ville_nom_unique IF NOT EXISTS FOR (v:Ville) REQUIRE v.nom IS UNIQUE;

// --- Roles et utilisateurs (Neo4j Enterprise) ---
CREATE ROLE fixit_writer IF NOT EXISTS;
CREATE ROLE fixit_reader IF NOT EXISTS;
GRANT MATCH {*} ON GRAPH neo4j NODES * TO fixit_reader;
GRANT MATCH {*} ON GRAPH neo4j RELATIONSHIPS * TO fixit_reader;
GRANT MATCH {*} ON GRAPH neo4j NODES * TO fixit_writer;
GRANT MATCH {*} ON GRAPH neo4j RELATIONSHIPS * TO fixit_writer;
GRANT CREATE ON GRAPH neo4j NODES * TO fixit_writer;
GRANT CREATE ON GRAPH neo4j RELATIONSHIPS * TO fixit_writer;
GRANT SET PROPERTY {*} ON GRAPH neo4j NODES * TO fixit_writer;
GRANT SET PROPERTY {*} ON GRAPH neo4j RELATIONSHIPS * TO fixit_writer;
// MERGE n'est pas un privilege GRANT
CREATE USER fixit_writer IF NOT EXISTS SET PASSWORD 'AppliNeo2026!' CHANGE NOT REQUIRED;
CREATE USER fixit_reader IF NOT EXISTS SET PASSWORD 'LectureNeo2026!' CHANGE NOT REQUIRED;
GRANT ROLE fixit_writer TO fixit_writer;
GRANT ROLE fixit_reader TO fixit_reader;

// --- Jeu de demonstration (ids = ids SQL Server) ---
MERGE (v:Ville {nom: 'Rabat'})
MERGE (cat:Categorie {id: 1}) SET cat.nom = 'Plomberie'
MERGE (s:Service {id: 1}) SET s.nom = 'Depannage fuite'
MERGE (p:Professionnel {id: 1}) SET p.nom = 'Yassine', p.ville = 'Rabat', p.note_moyenne = 4.9
MERGE (c:Client {id: 1}) SET c.nom = 'Client Demo', c.ville = 'Rabat'
MERGE (p)-[:PROPOSE]->(s)
MERGE (s)-[:APPARTIENT_A]->(cat)
MERGE (p)-[:SITUE_DANS]->(v)
MERGE (c)-[:HABITE_DANS]->(v)
MERGE (c)-[:A_RESERVE]->(s)
MERGE (c)-[:A_NOTE {note: 5}]->(p);

// Alias imposes par le cahier des charges (meme graphe, noms longs)
MATCH (p:Professionnel {id: 1})-[:PROPOSE]->(s:Service {id: 1})
MERGE (p)-[:PROFESSIONNEL_PROPOSE_SERVICE]->(s);
MATCH (c:Client {id: 1})-[:A_RESERVE]->(s:Service {id: 1})
MATCH (p:Professionnel {id: 1})
MERGE (c)-[:CLIENT_RESERVE_PROFESSIONNEL]->(p);
MATCH (c:Client {id: 1})-[:HABITE_DANS]->(v:Ville {nom: 'Rabat'})
MATCH (s:Service {id: 1})
MERGE (c)-[:CLIENT_DEMANDE_SERVICE]->(s);
MATCH (p:Professionnel {id: 1})-[:SITUE_DANS]->(v:Ville {nom: 'Rabat'})
MERGE (p)-[:PROFESSIONNEL_SITUE_A]->(v);
