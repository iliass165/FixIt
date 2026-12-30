// FixIt - Initialisation MongoDB (base fixit)
// Execution : docker exec -i fixit-mongo1 mongosh -u iliass -p "AdminFix2026!" --authenticationDatabase admin --file mongo_init.js
// Note : ce script cree les collections/index et les utilisateurs si absents.
// Les mots de passe doivent etre adaptes depuis .env (jamais en dur en production).
// Si les utilisateurs existent deja, ce script met a jour leurs mots de passe et roles.

const dbName = "fixit";
const targetDb = db.getSiblingDB(dbName);

function ensureUser(dbh, user, pwd, roles) {
  const existing = dbh.getUser(user);
  if (existing) {
    dbh.updateUser(user, { pwd: pwd, roles: roles });
    print("User updated: " + user);
  } else {
    dbh.createUser({ user: user, pwd: pwd, roles: roles });
    print("User created: " + user);
  }
}

// Utilisateurs dans la base admin
const adminDb = db.getSiblingDB("admin");
ensureUser(adminDb, "iliass", "AdminFix2026!", [{ role: "root", db: "admin" }]);
ensureUser(adminDb, "riham", "AppFix2026!", [{ role: "readWrite", db: "fixit" }]);
ensureUser(adminDb, "oumnia", "ReadFix2026!", [{ role: "read", db: "fixit" }]);

// Collections de la base fixit
const collections = [
  "profils_detail",
  "demandes_detail",
  "conversations",
  "messages",
  "avis",
  "notifications",
  "historiques"
];
collections.forEach(function (c) {
  targetDb.createCollection(c);
  print("Collection ok: " + c);
});

// Index
targetDb.profils_detail.createIndex({ professionnel_id: 1 }, { unique: true });
targetDb.demandes_detail.createIndex({ reservation_id: 1 }, { unique: true });
targetDb.conversations.createIndex({ reservation_id: 1 });
targetDb.conversations.createIndex({ client_id: 1, professionnel_id: 1 });
targetDb.messages.createIndex({ conversation_id: 1, date_envoi: 1 });
targetDb.messages.createIndex({ expediteur_id: 1 });
targetDb.avis.createIndex({ professionnel_id: 1, date_publication: -1 });
targetDb.avis.createIndex({ client_id: 1 });
targetDb.avis.createIndex({ reservation_id: 1 }, { unique: true });
targetDb.notifications.createIndex({ utilisateur_id: 1, date_creation: -1 });
targetDb.notifications.createIndex({ utilisateur_id: 1, lu: 1 });
targetDb.historiques.createIndex({ reservation_id: 1 });
targetDb.historiques.createIndex({ professionnel_id: 1, date_fin: -1 });

// Verifier
printjson(targetDb.getCollectionNames());
print("MongoDB init termine.");
