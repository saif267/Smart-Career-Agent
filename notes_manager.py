import sqlite3
from datetime import datetime, timezone

from config import NOTES_DB


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_connection():

    connection = sqlite3.connect(str(NOTES_DB))

    connection.row_factory = sqlite3.Row

    return connection


# ==========================================
# CREATE NOTES TABLE
# ==========================================

def initialize_notes_db():

    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS notes (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                title TEXT NOT NULL,

                content TEXT NOT NULL,

                created_at TEXT NOT NULL

            )
        """)

        conn.commit()


# Initialize database automatically
initialize_notes_db()


# ==========================================
# 1. SAVE NOTE
# ==========================================

def save_note(title: str, content: str, approved: bool = False):

    # Require explicit user approval
    if approved is not True:

        return {
            "success": False,
            "approval_required": True,
            "message": "User approval is required before saving."
        }

    try:

        if not title.strip() or not content.strip():
            raise ValueError("Title and content cannot be empty.")

        created_at = datetime.now(
            timezone.utc
        ).isoformat()

        with get_connection() as conn:

            cursor = conn.execute(
                """
                INSERT INTO notes (title, content, created_at)
                VALUES (?, ?, ?)
                """,
                (title.strip(), content.strip(), created_at)
            )

            note_id = cursor.lastrowid

            conn.commit()

        return {
            "success": True,
            "message": "Note saved successfully.",
            "note_id": note_id,
            "title": title
        }

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }


# ==========================================
# 2. LIST ALL NOTES
# ==========================================

def list_notes():

    try:

        with get_connection() as conn:

            rows = conn.execute(
                """
                SELECT * FROM notes
                ORDER BY id DESC
                """
            ).fetchall()

        return {
            "success": True,
            "total_notes": len(rows),
            "notes": [dict(row) for row in rows]
        }

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }


# ==========================================
# 3. SEARCH NOTES
# ==========================================

def search_notes(keyword: str):

    try:

        if not keyword.strip():
            raise ValueError("Search keyword cannot be empty.")

        with get_connection() as conn:

            rows = conn.execute(
                """
                SELECT * FROM notes
                WHERE title LIKE ? OR content LIKE ?
                ORDER BY id DESC
                """,
                (
                    f"%{keyword.strip()}%",
                    f"%{keyword.strip()}%"
                )
            ).fetchall()

        return {
            "success": True,
            "keyword": keyword,
            "total_matches": len(rows),
            "notes": [dict(row) for row in rows]
        }

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }


# ==========================================
# 4. DELETE NOTE
# ==========================================

def delete_note(note_id: int, approved: bool = False):

    # Require explicit user approval
    if approved is not True:

        return {
            "success": False,
            "approval_required": True,
            "message": "User approval is required before deleting."
        }

    try:

        with get_connection() as conn:

            cursor = conn.execute(
                "DELETE FROM notes WHERE id = ?",
                (note_id,)
            )

            conn.commit()

            if cursor.rowcount == 0:

                return {
                    "success": False,
                    "message": "Note not found."
                }

        return {
            "success": True,
            "message": "Note deleted successfully.",
            "note_id": note_id
        }

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }
