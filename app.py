from flask import Flask, render_template, request, jsonify
import sqlite3

app = Flask(__name__)

# ---------------- DATABASE CONNECTION ----------------
def get_db():
    conn = sqlite3.connect("notes.db")
    conn.row_factory = sqlite3.Row
    return conn


# ---------------- CREATE TABLE + INDEX ----------------
conn = get_db()
conn.execute("""
CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    content TEXT
)
""")

# 🔥 Index for fast search
conn.execute("CREATE INDEX IF NOT EXISTS idx_content ON notes(content)")

conn.close()


# ---------------- HOME PAGE ----------------
@app.route("/")
def index():
    return render_template("index.html")


# ---------------- GET NOTES (SEARCH) ----------------
@app.route("/notes")
def get_notes():
    query = request.args.get("q", "")
    conn = get_db()

    if query:
        notes = conn.execute(
            "SELECT * FROM notes WHERE content LIKE ?",
            ("%" + query + "%",)
        ).fetchall()
    else:
        notes = conn.execute("SELECT * FROM notes").fetchall()

    conn.close()

    return jsonify([dict(note) for note in notes])


# ---------------- ADD NOTE ----------------
@app.route("/add", methods=["POST"])
def add_note():
    data = request.get_json()
    content = data.get("content", "").strip()

    if content == "":
        return jsonify({"error": "Empty note"}), 400

    conn = get_db()
    conn.execute("INSERT INTO notes (content) VALUES (?)", (content,))
    conn.commit()
    conn.close()

    return jsonify({"message": "Note added"})


# ---------------- DELETE NOTE ----------------
@app.route("/delete/<int:id>", methods=["DELETE"])
def delete_note(id):
    conn = get_db()
    conn.execute("DELETE FROM notes WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return jsonify({"message": "Deleted"})


# ---------------- UPDATE NOTE (PROPER EDIT) ----------------
@app.route("/update/<int:id>", methods=["PUT"])
def update_note(id):
    data = request.get_json()
    content = data.get("content", "").strip()

    if content == "":
        return jsonify({"error": "Empty note"}), 400

    conn = get_db()
    conn.execute("UPDATE notes SET content=? WHERE id=?", (content, id))
    conn.commit()
    conn.close()

    return jsonify({"message": "Updated"})


# ---------------- RUN SERVER ----------------
if __name__ == "__main__":
    app.run(debug=True)