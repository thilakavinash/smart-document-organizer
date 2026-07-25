import sqlite3
conn = sqlite3.connect('storage/app.db')
cur = conn.cursor()
cur.execute("SELECT id, original_filename, document_type, confidence_score, llm_used, llm_provider, llm_confidence, llm_reasoning FROM documents WHERE document_type = 'Unclassified'")
for row in cur.fetchall():
    print(row)
