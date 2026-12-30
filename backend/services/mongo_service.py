import logging
from datetime import datetime, timezone

from django.conf import settings
from pymongo import MongoClient
from pymongo.errors import PyMongoError

logger = logging.getLogger(__name__)


_client = None


def _get_db():
    # Replica Set Docker : depuis l'hote Windows, les noms mongo1/2/3 ne sont
    # pas resolus. On utilise donc une URI directe (directConnection=true)
    # vers 127.0.0.1:27017 (mongo1). Le PRIMARY actuel est mongo3, mais une
    # lecture/ecriture directe sur un SECONDARY echoue en ecriture : on liste
    # les trois ports hote et on retient le premier qui repond en PRIMARY.
    global _client
    if _client is None:
        candidates = [
            settings.MONGO_DIRECT_URI,
            "mongodb://riham:AppFix2026!@127.0.0.1:27019/fixit?directConnection=true&authSource=admin",
            "mongodb://riham:AppFix2026!@127.0.0.1:27018/fixit?directConnection=true&authSource=admin",
        ]
        last_exc = None
        for uri in candidates:
            try:
                c = MongoClient(uri, serverSelectionTimeoutMS=3000)
                c.admin.command("ping")
                hello = c.admin.command("hello")
                if hello.get("isWritablePrimary") or hello.get("ismaster"):
                    _client = c
                    break
                last_exc = PyMongoError("not primary: " + uri)
                c.close()
            except PyMongoError as exc:
                last_exc = exc
        if _client is None:
            raise last_exc or PyMongoError("MongoDB indisponible")
    return _client[settings.MONGO_DB]


def _now():
    return datetime.now(timezone.utc)


def upsert_professional_detail(professionnel_id, data):
    try:
        db = _get_db()
        doc = {
            "professionnel_id": int(professionnel_id),
            "bio": data.get("bio", ""),
            "competences": data.get("competences", []),
            "experiences": data.get("experiences", []),
            "certifications": data.get("certifications", []),
            "langues": data.get("langues", []),
            "photos_portfolio": data.get("photos_portfolio", []),
            "_updated_at": _now(),
        }
        db.profils_detail.update_one(
            {"professionnel_id": doc["professionnel_id"]},
            {"$set": doc},
            upsert=True,
        )
        return True
    except (PyMongoError, ValueError) as exc:
        logger.warning("MongoDB upsert_professional_detail failed: %s", exc)
        return False


def get_professional_detail(professionnel_id):
    try:
        db = _get_db()
        doc = db.profils_detail.find_one({"professionnel_id": int(professionnel_id)})
        if doc:
            doc["_id"] = str(doc["_id"])
            for key in ("_updated_at",):
                if doc.get(key):
                    doc[key] = doc[key].isoformat()
        return doc
    except (PyMongoError, ValueError) as exc:
        logger.warning("MongoDB get_professional_detail failed: %s", exc)
        return None


def create_booking_detail(reservation_id, client_id, professionnel_id, data):
    try:
        db = _get_db()
        doc = {
            "reservation_id": int(reservation_id),
            "client_id": int(client_id),
            "professionnel_id": int(professionnel_id),
            "description_probleme": data.get("description_probleme", ""),
            "photos_probleme": data.get("photos_probleme", []),
            "equipements_concernes": data.get("equipements_concernes", []),
            "acces_logement": data.get("acces_logement", ""),
        }
        db.demandes_detail.update_one(
            {"reservation_id": doc["reservation_id"]},
            {"$set": doc},
            upsert=True,
        )
        return True
    except (PyMongoError, ValueError) as exc:
        logger.warning("MongoDB create_booking_detail failed: %s", exc)
        return False


def get_booking_detail(reservation_id):
    try:
        db = _get_db()
        doc = db.demandes_detail.find_one({"reservation_id": int(reservation_id)})
        if doc:
            doc["_id"] = str(doc["_id"])
        return doc
    except (PyMongoError, ValueError) as exc:
        logger.warning("MongoDB get_booking_detail failed: %s", exc)
        return None


def ensure_conversation(reservation_id, client_id, professionnel_id):
    try:
        db = _get_db()
        db.conversations.update_one(
            {"reservation_id": int(reservation_id)},
            {
                "$setOnInsert": {
                    "reservation_id": int(reservation_id),
                    "client_id": int(client_id),
                    "professionnel_id": int(professionnel_id),
                    "created_at": _now(),
                }
            },
            upsert=True,
        )
        return True
    except (PyMongoError, ValueError) as exc:
        logger.warning("MongoDB ensure_conversation failed: %s", exc)
        return False


def add_message(conversation_id, expediteur_id, contenu):
    try:
        db = _get_db()
        msg = {
            "conversation_id": int(conversation_id),
            "expediteur_id": int(expediteur_id),
            "contenu": contenu,
            "date_envoi": _now(),
            "lu": False,
        }
        result = db.messages.insert_one(msg)
        msg["_id"] = str(result.inserted_id)
        msg["date_envoi"] = msg["date_envoi"].isoformat()
        return msg
    except (PyMongoError, ValueError) as exc:
        logger.warning("MongoDB add_message failed: %s", exc)
        return None


def list_messages(conversation_id):
    try:
        db = _get_db()
        docs = list(
            db.messages.find({"conversation_id": int(conversation_id)}).sort(
                "date_envoi", 1
            )
        )
        for doc in docs:
            doc["_id"] = str(doc["_id"])
            if doc.get("date_envoi"):
                doc["date_envoi"] = doc["date_envoi"].isoformat()
        return docs
    except (PyMongoError, ValueError) as exc:
        logger.warning("MongoDB list_messages failed: %s", exc)
        return []


def create_review(reservation_id, client_id, professionnel_id, note, commentaire):
    try:
        db = _get_db()
        doc = {
            "reservation_id": int(reservation_id),
            "client_id": int(client_id),
            "professionnel_id": int(professionnel_id),
            "note": int(note),
            "commentaire": commentaire or "",
            "date_publication": _now(),
        }
        db.avis.update_one(
            {"reservation_id": doc["reservation_id"]}, {"$set": doc}, upsert=True
        )
        return True
    except (PyMongoError, ValueError) as exc:
        logger.warning("MongoDB create_review failed: %s", exc)
        return False


def create_notification(utilisateur_id, type_notification, contenu):
    try:
        db = _get_db()
        db.notifications.insert_one(
            {
                "utilisateur_id": int(utilisateur_id),
                "type": type_notification,
                "contenu": contenu,
                "date_creation": _now(),
                "lu": False,
            }
        )
        return True
    except (PyMongoError, ValueError) as exc:
        logger.warning("MongoDB create_notification failed: %s", exc)
        return False


def list_notifications(utilisateur_id):
    try:
        db = _get_db()
        docs = list(
            db.notifications.find({"utilisateur_id": int(utilisateur_id)})
            .sort("date_creation", -1)
            .limit(50)
        )
        for doc in docs:
            doc["_id"] = str(doc["_id"])
            if doc.get("date_creation"):
                doc["date_creation"] = doc["date_creation"].isoformat()
        return docs
    except (PyMongoError, ValueError) as exc:
        logger.warning("MongoDB list_notifications failed: %s", exc)
        return []
