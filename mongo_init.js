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


const adminDb = db.getSiblingDB("admin");
ensureUser(adminDb, "iliass", "AdminFix2026!", [{ role: "root", db: "admin" }]);
ensureUser(adminDb, "riham", "AppFix2026!", [{ role: "readWrite", db: "fixit" }]);
ensureUser(adminDb, "oumnia", "ReadFix2026!", [{ role: "read", db: "fixit" }]);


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


printjson(targetDb.getCollectionNames());
print("MongoDB init termine.");
