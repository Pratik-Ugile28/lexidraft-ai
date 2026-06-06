
import sqlite3
import json

connection = sqlite3.connect("lexidraft.db", check_same_thread=False)

cursor = connection.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS edits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    original TEXT,
    edited TEXT,
    timestamp TEXT,
    analysis TEXT
)
''')

connection.commit()


def insert_edit(original, edited, timestamp, analysis=None):
    analysis_json = json.dumps(analysis or {})
    cursor.execute(
        '''
        INSERT INTO edits (original, edited, timestamp, analysis)
        VALUES (?, ?, ?, ?)
        ''',
        (original, edited, timestamp, analysis_json)
    )
    connection.commit()


def get_all_edits():
    cursor.execute('SELECT original, edited, timestamp, analysis FROM edits ORDER BY id DESC')
    rows = cursor.fetchall()
    return [
        {
            "original": row[0],
            "edited": row[1],
            "timestamp": row[2],
            "analysis": json.loads(row[3]) if row[3] else {}
        }
        for row in rows
    ]
