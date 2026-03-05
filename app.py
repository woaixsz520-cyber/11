import os
import sqlite3
from datetime import datetime
from pathlib import Path
from flask import Flask, request, jsonify, render_template, send_from_directory, abort

APP_DIR = Path(__file__).parent
DB_PATH = APP_DIR / "album.db"
UPLOAD_DIR = APP_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_EXT = {".jpg", ".jpeg", ".png", ".gif", ".webp"}

app = Flask(__name__, template_folder="templates", static_folder="static")


def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with db() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS photos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            album TEXT NOT NULL,
            filename TEXT NOT NULL,
            orig_name TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """)
init_db()


def safe_ext(filename: str) -> str:
    return Path(filename).suffix.lower()


def unique_filename(original_name: str) -> str:
    # 用时间戳+随机熵避免重名
    ext = safe_ext(original_name)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    return f"{stamp}{ext}"


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/uploads/<path:filename>")
def uploaded_file(filename):
    return send_from_directory(UPLOAD_DIR, filename)


@app.get("/api/albums")
def list_albums():
    q = request.args.get("q", "").strip().lower()
    with db() as conn:
        rows = conn.execute("SELECT DISTINCT album FROM photos ORDER BY album ASC").fetchall()
    albums = [r["album"] for r in rows]
    if q:
        albums = [a for a in albums if q in a.lower()]
    return jsonify({"albums": albums})


@app.get("/api/photos")
def list_photos():
    album = request.args.get("album", "").strip()
    q = request.args.get("q", "").strip().lower()

    sql = "SELECT * FROM photos"
    params = []
    clauses = []

    if album:
        clauses.append("album = ?")
        params.append(album)

    if q:
        clauses.append("(LOWER(orig_name) LIKE ? OR LOWER(album) LIKE ?)")
        params.extend([f"%{q}%", f"%{q}%"])

    if clauses:
        sql += " WHERE " + " AND ".join(clauses)

    sql += " ORDER BY id DESC"

    with db() as conn:
        rows = conn.execute(sql, params).fetchall()

    photos = [{
        "id": r["id"],
        "album": r["album"],
        "filename": r["filename"],
        "orig_name": r["orig_name"],
        "created_at": r["created_at"],
        "url": f"/uploads/{r['filename']}"
    } for r in rows]

    return jsonify({"photos": photos})


@app.post("/api/upload")
def upload():
    # multipart/form-data: file, album
    if "file" not in request.files:
        return jsonify({"error": "missing file"}), 400

    file = request.files["file"]
    album = (request.form.get("album") or "默认相册").strip()
    if not album:
        album = "默认相册"

    if file.filename is None or file.filename.strip() == "":
        return jsonify({"error": "empty filename"}), 400

    ext = safe_ext(file.filename)
    if ext not in ALLOWED_EXT:
        return jsonify({"error": f"不支持的格式：{ext}（支持 {sorted(ALLOWED_EXT)}）"}), 400

    save_name = unique_filename(file.filename)
    save_path = UPLOAD_DIR / save_name
    file.save(save_path)

    with db() as conn:
        conn.execute(
            "INSERT INTO photos(album, filename, orig_name, created_at) VALUES(?,?,?,?)",
            (album, save_name, file.filename, datetime.now().isoformat(timespec="seconds"))
        )

    return jsonify({"ok": True})


@app.delete("/api/photos/<int:photo_id>")
def delete_photo(photo_id: int):
    with db() as conn:
        row = conn.execute("SELECT * FROM photos WHERE id = ?", (photo_id,)).fetchone()
        if not row:
            abort(404)

        # 先删文件
        fn = row["filename"]
        path = UPLOAD_DIR / fn
        if path.exists():
            path.unlink()

        conn.execute("DELETE FROM photos WHERE id = ?", (photo_id,))

    return jsonify({"ok": True})


if __name__ == "__main__":
    # 本地开发运行
    app.run(host="127.0.0.1", port=5000, debug=True)
