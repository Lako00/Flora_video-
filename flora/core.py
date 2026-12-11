"""Armazenamento privado, metadados e diagnóstico. Sem inferência de IA."""
import json
import os
import platform
import shutil
import sqlite3
import subprocess
import uuid
from pathlib import Path

MAX_BYTES = 100 * 1024 * 1024
EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".webm"}
ROOT = Path(os.environ.get("FLORA_DATA", "data")).resolve()


def probe(path):
    if not shutil.which("ffprobe"):
        raise RuntimeError("FFprobe não instalado.")
    cmd = ["ffprobe", "-v", "error", "-show_format", "-show_streams",
           "-of", "json", str(path)]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if proc.returncode:
        raise ValueError("Arquivo de vídeo inválido ou incompatível.")
    result = json.loads(proc.stdout)
    video = next((s for s in result.get("streams", []) if
                  s.get("codec_type") == "video" and
                  not s.get("disposition", {}).get("attached_pic")), None)
    if not video:
        raise ValueError("Nenhuma faixa de vídeo encontrada.")
    return {"width": video.get("width"), "height": video.get("height"),
            "fps": video.get("avg_frame_rate"), "codec": video.get("codec_name"),
            "duration": result.get("format", {}).get("duration"),
            "audio": any(s.get("codec_type") == "audio" for s in result.get("streams", []))}


class Projects:
    def __init__(self, root=ROOT):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS projects (
                id TEXT PRIMARY KEY, title TEXT NOT NULL, filename TEXT NOT NULL,
                metadata TEXT NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP)""")

    def connect(self):
        db = sqlite3.connect(self.root / "projects.sqlite")
        db.row_factory = sqlite3.Row
        return db

    def create(self, title, filename, content):
        suffix = Path(filename).suffix.lower()
        if suffix not in EXTENSIONS or not 0 < len(content) <= MAX_BYTES:
            raise ValueError("Formato inválido ou arquivo superior a 100 MiB.")
        title = title.strip()
        if not title or len(title) > 120:
            raise ValueError("Informe um título de 1 a 120 caracteres.")
        project_id = uuid.uuid4().hex
        folder = self.root / project_id
        folder.mkdir()
        media = folder / ("original" + suffix)
        try:
            media.write_bytes(content)
            meta = probe(media)
            with self.connect() as db:
                db.execute("INSERT INTO projects(id,title,filename,metadata) VALUES(?,?,?,?)",
                           (project_id, title, media.name, json.dumps(meta)))
        except Exception:
            shutil.rmtree(folder)
            raise
        return project_id

    def list(self):
        with self.connect() as db:
            return [dict(row) for row in db.execute(
                "SELECT * FROM projects ORDER BY created DESC, id")]

    def get(self, project_id):
        with self.connect() as db:
            row = db.execute("SELECT * FROM projects WHERE id=?", (project_id,)).fetchone()
        if row is None:
            raise KeyError("Projeto inexistente.")
        return dict(row)

    def media(self, project_id):
        row = self.get(project_id)
        return self.root / row["id"] / row["filename"]

    def delete(self, project_id):
        row = self.get(project_id)
        shutil.rmtree(self.root / row["id"], ignore_errors=False)
        with self.connect() as db:
            db.execute("DELETE FROM projects WHERE id=?", (project_id,))


def diagnose(root=ROOT):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    gpu = "NVIDIA não detectada ou nvidia-smi indisponível."
    if shutil.which("nvidia-smi"):
        try:
            proc = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total",
                                   "--format=csv,noheader"], capture_output=True,
                                  text=True, timeout=5)
            if proc.returncode == 0 and proc.stdout.strip():
                gpu = proc.stdout.strip()
        except (OSError, subprocess.TimeoutExpired):
            pass
    return {"Sistema": platform.platform(), "Python": platform.python_version(),
            "CPUs lógicas": os.cpu_count(), "GPU NVIDIA / VRAM": gpu,
            "FFmpeg": bool(shutil.which("ffmpeg")),
            "FFprobe": bool(shutil.which("ffprobe")),
            "Disco livre (GiB)": round(shutil.disk_usage(root).free / 1024**3, 1)}
