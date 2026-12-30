import logging

from django.conf import settings
from neo4j import GraphDatabase
from neo4j.exceptions import Neo4jError

logger = logging.getLogger(__name__)


_driver = None


def _get_driver():
    global _driver
    if _driver is None:
        _driver = GraphDatabase.driver(
            settings.NEO4J_URI,
            auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD),
        )
    return _driver


def _run(query, **params):
    try:
        with _get_driver().session() as session:
            result = session.run(query, **params)
            return [record.data() for record in result]
    except (Neo4jError, Exception) as exc:  # noqa: BLE001
        logger.warning("Neo4j query failed: %s | %s", exc, query[:120])
        return []


def sync_professional(professionnel_id, nom, ville, note_moyenne, services):
    """MERGE professionnel + relations vers ses services et sa ville."""
    params = {
        "pid": int(professionnel_id),
        "nom": nom,
        "ville": ville or "",
        "note": float(note_moyenne or 0),
        "services": [
            {"id": int(s["id"]), "nom": s.get("nom", "")} for s in (services or [])
        ],
    }
    _run(
        """
        MERGE (p:Professionnel {id: $pid})
        SET p.nom = $nom, p.ville = $ville, p.note_moyenne = $note
        WITH p
        FOREACH (s IN $services |
            MERGE (svc:Service {id: s.id})
            SET svc.nom = s.nom
            MERGE (p)-[:PROPOSE]->(svc)
            MERGE (p)-[:PROFESSIONNEL_PROPOSE_SERVICE]->(svc)
        )
        WITH p
        MERGE (v:Ville {nom: $ville})
        MERGE (p)-[:SITUE_DANS]->(v)
        MERGE (p)-[:PROFESSIONNEL_SITUE_A]->(v)
        RETURN p.id AS id
        """,
        **params,
    )


def sync_booking(client_id, client_nom, client_ville, professionnel_id, service_id, service_nom):
    _run(
        """
        MERGE (c:Client {id: $cid})
        SET c.nom = $cnom, c.ville = $cville
        MERGE (p:Professionnel {id: $pid})
        MERGE (s:Service {id: $sid})
        SET s.nom = $snom
        MERGE (c)-[:A_RESERVE]->(s)
        MERGE (c)-[:CLIENT_DEMANDE_SERVICE]->(s)
        MERGE (c)-[:CLIENT_RESERVE_PROFESSIONNEL]->(p)
        WITH c
        MERGE (v:Ville {nom: $cville})
        MERGE (c)-[:HABITE_DANS]->(v)
        RETURN c.id AS id
        """,
        cid=int(client_id),
        cnom=client_nom or "",
        cville=client_ville or "",
        pid=int(professionnel_id),
        sid=int(service_id),
        snom=service_nom or "",
    )


def sync_review(client_id, professionnel_id, note):
    _run(
        """
        MERGE (c:Client {id: $cid})
        MERGE (p:Professionnel {id: $pid})
        MERGE (c)-[r:A_NOTE]->(p)
        SET r.note = $note
        RETURN c.id AS id
        """,
        cid=int(client_id),
        pid=int(professionnel_id),
        note=int(note),
    )


def similar_professionals(professionnel_id):
    rows = _run(
        """
        MATCH (p:Professionnel {id: $pid})-[:PROPOSE]->(s:Service)
        <-[:PROPOSE]-(autre:Professionnel)
        WHERE autre.id <> $pid
        RETURN autre.id AS id, autre.nom AS nom, autre.ville AS ville,
               autre.note_moyenne AS note_moyenne, count(s) AS services_communs
        ORDER BY services_communs DESC, autre.note_moyenne DESC
        LIMIT 5
        """,
        pid=int(professionnel_id),
    )
    return rows


def recommendations_for_client(client_id):
    rows = _run(
        """
        MATCH (c:Client {id: $cid})-[:HABITE_DANS]->(v:Ville)
        MATCH (p:Professionnel)-[:SITUE_DANS]->(v)
        RETURN p.id AS id, p.nom AS nom, p.note_moyenne AS note_moyenne, v.nom AS ville
        ORDER BY p.note_moyenne DESC
        LIMIT 5
        """,
        cid=int(client_id),
    )
    if rows:
        return rows
    return _run(
        """
        MATCH (c:Client {id: $cid})-[:A_RESERVE]->(s:Service)
        <-[:A_RESERVE]-(similaire:Client)
        MATCH (similaire)-[:A_RESERVE]->(recommande:Service)
        WHERE recommande.id <> s.id
        RETURN recommande.id AS id, recommande.nom AS nom,
               count(*) AS popularite
        ORDER BY popularite DESC
        LIMIT 5
        """,
        cid=int(client_id),
    )
