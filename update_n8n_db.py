import sqlite3
import os
import json

db_path = os.path.expanduser("~/.n8n/database.sqlite")
workflow_file = os.path.abspath("automation/n8n_standalone_visual.json")

print("[N8N DB] Updating local n8n SQLite database with Manual Trigger Workflow...")

if not os.path.exists(db_path):
    print(f"[ERROR] n8n database not found at {db_path}")
    exit(1)

with open(workflow_file, "r", encoding="utf-8") as f:
    wf_json = json.load(f)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Check existing workflows
cursor.execute("SELECT id, name FROM workflow_entity WHERE name LIKE '%Paddy%'")
rows = cursor.fetchall()

nodes_json = json.dumps(wf_json.get("nodes", []))
connections_json = json.dumps(wf_json.get("connections", {}))

if rows:
    wf_id = rows[0][0]
    cursor.execute("""
        UPDATE workflow_entity
        SET nodes = ?, connections = ?, active = 1, updatedAt = DATETIME('now')
        WHERE id = ?
    """, (nodes_json, connections_json, wf_id))
    print(f"[SUCCESS] Updated existing workflow (ID: {wf_id}) in n8n database!")
else:
    cursor.execute("""
        INSERT INTO workflow_entity (name, active, nodes, connections, createdAt, updatedAt)
        VALUES (?, 1, ?, ?, DATETIME('now'), DATETIME('now'))
    """, (wf_json.get("name"), nodes_json, connections_json))
    print("[SUCCESS] Inserted fresh workflow into n8n database!")

# Update user email to demoshop@gmail.com
try:
    cursor.execute("UPDATE user SET email = 'demoshop@gmail.com' WHERE email = 'sangisettisaicharan1@gmail.com'")
    print("[SUCCESS] Updated n8n user email to demoshop@gmail.com")
except Exception as e:
    print("[N8N USER UPDATE NOTICE]", e)

conn.commit()
conn.close()
print("[DONE] Refresh http://localhost:5678 to see your updated workflow.")
