import relate
from datetime import datetime, timezone


class AgentGraphMemory:
    """Embedded Neo4j Relate graph memory for AI agents."""

    def __init__(self, db_path: str = "./agent_memory.rl"):
        self.db_path = db_path
        self.conn = relate.connect(db_path)
        self._init_schema()

    def _init_schema(self) -> None:
        self.conn.execute(
            "CREATE CONSTRAINT entity_name IF NOT EXISTS "
            "FOR (e:Entity) REQUIRE e.name IS UNIQUE"
        )

    def remember_fact(
        self,
        subject: str,
        subject_type: str,
        relation: str,
        obj: str,
        obj_type: str,
        source: str = "conversation",
    ) -> None:
        """Upsert two entities and connect them with a typed relationship."""
        timestamp = datetime.now(timezone.utc).isoformat()
        clean_rel = "".join(c if c.isalnum() or c == "_" else "_" for c in relation.upper())

        query = f"""
        MERGE (s:Entity {{name: $subject}})
        ON CREATE SET s.type = $subject_type, s.created_at = $ts
        SET s.updated_at = $ts

        MERGE (o:Entity {{name: $obj}})
        ON CREATE SET o.type = $obj_type, o.created_at = $ts
        SET o.updated_at = $ts

        MERGE (s)-[r:{clean_rel}]->(o)
        ON CREATE SET r.created_at = $ts, r.source = $source
        SET r.updated_at = $ts
        """
        self.conn.execute(
            query,
            {
                "subject": subject,
                "subject_type": subject_type,
                "obj": obj,
                "obj_type": obj_type,
                "source": source,
                "ts": timestamp,
            },
        )

    def recall_context(self, entity_name: str, hops: int = 2) -> list[dict]:
        """Traverse up to N hops around an entity to retrieve connected memory."""
        query = f"""
        MATCH path = (start:Entity {{name: $name}})-[r*1..{hops}]-(neighbor:Entity)
        RETURN start.name AS source,
               [rel IN relationships(path) | type(rel)] AS path_relations,
               neighbor.name AS related_entity,
               neighbor.type AS related_type
        LIMIT 25
        """
        cursor = self.conn.execute(query, {"name": entity_name})
        return [dict(row) for row in cursor]

    def search_entities(self, keyword: str) -> list[dict]:
        """Find stored entities matching a substring."""
        query = """
        MATCH (e:Entity)
        WHERE toLower(e.name) CONTAINS toLower($kw)
        RETURN e.name AS name, e.type AS type, e.updated_at AS updated_at
        """
        cursor = self.conn.execute(query, {"kw": keyword})
        return [dict(row) for row in cursor]

    def close(self) -> None:
        self.conn.close()
