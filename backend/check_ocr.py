import sqlite3
conn = sqlite3.connect('storage/app.db')
cur = conn.cursor()
cur.execute("SELECT id, original_filename, LENGTH(extracted_text), ocr_confidence FROM documents WHERE id IN (3,6,7,15,17,18,19)")
for row in cur.fetchall():
    print(row)
