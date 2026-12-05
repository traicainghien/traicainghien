"""Restore the official website publishing workflow in n8n.

This script is intentionally scoped to the official Flow 03 ID only.
It is run on the VPS where the n8n SQLite database is mounted.
"""

import json
import sqlite3
import uuid
from datetime import datetime, timezone


DB_PATH = "/root/n8n_data/database.sqlite"
FLOW_PATH = "/root/traicainghien/scripts/flow_03_n8n.json"
FLOW_ID = "Lj3wvfAe0CEqnWbQ"
TEMPLATE_ID = "E6PVBHKrtYPlfevu"


def restore_flow() -> dict:
    with open(FLOW_PATH, encoding="utf-8") as handle:
        payload = json.load(handle)
    if isinstance(payload, list):
        if len(payload) != 1:
            raise RuntimeError("Flow 03 configuration must contain exactly one workflow")
        payload = payload[0]

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()
    cursor.execute("PRAGMA table_info(workflow_entity)")
    columns = [row[1] for row in cursor.fetchall()]

    cursor.execute("SELECT * FROM workflow_entity WHERE id = ?", (TEMPLATE_ID,))
    template = cursor.fetchone()
    if template is None:
        raise RuntimeError("official template workflow not found")

    row = dict(template)
    version_id = str(uuid.uuid4())
    row.update(
        {
            "id": FLOW_ID,
            "name": payload["name"],
            "active": 1,
            "nodes": json.dumps(payload["nodes"], ensure_ascii=False),
            "connections": json.dumps(payload["connections"], ensure_ascii=False),
            "settings": json.dumps(payload.get("settings", {}), ensure_ascii=False),
            "staticData": None,
            "versionId": version_id,
            "activeVersionId": version_id,
        }
    )
    if "pinData" in columns:
        row["pinData"] = None
    if "versionCounter" in columns:
        row["versionCounter"] = 1
    if "triggerCount" in columns:
        row["triggerCount"] = 0
    if "updatedAt" in columns:
        row["updatedAt"] = datetime.now(timezone.utc).isoformat()

    cursor.execute("SELECT 1 FROM workflow_entity WHERE id = ?", (FLOW_ID,))
    exists = cursor.fetchone() is not None
    if exists:
        editable = [column for column in columns if column != "id"]
        assignments = ", ".join(f"{column} = ?" for column in editable)
        cursor.execute(
            f"UPDATE workflow_entity SET {assignments} WHERE id = ?",
            [row.get(column) for column in editable] + [FLOW_ID],
        )
    else:
        placeholders = ", ".join("?" for _ in columns)
        cursor.execute(
            f"INSERT INTO workflow_entity ({', '.join(columns)}) VALUES ({placeholders})",
            [row.get(column) for column in columns],
        )

    connection.commit()
    cursor.execute(
        "SELECT id, name, active, versionId, activeVersionId "
        "FROM workflow_entity WHERE id = ?",
        (FLOW_ID,),
    )
    result = dict(cursor.fetchone())
    connection.close()
    return result


if __name__ == "__main__":
    print(json.dumps(restore_flow(), ensure_ascii=True))
