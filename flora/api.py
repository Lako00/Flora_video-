"""API privada, de usuário único, com autenticação HTTP Basic."""
import os
import secrets
import base64
import json
import subprocess
from pathlib import Path
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from flora.core import Projects, diagnose, ROOT, MAX_BYTES


def create_app(root=ROOT, password=None, dist=None):
    app = FastAPI(title="FLORA VIDEO AI", version="0.2.0", docs_url=None,
                  redoc_url=None, openapi_url=None)
    db = Projects(root)
    password = password if password is not None else os.getenv("FLORA_PASSWORD", "")
    user = os.getenv("FLORA_USER", "flora")
    dist = Path(dist) if dist is not None else Path(__file__).resolve().parents[1] / "frontend" / "dist"

    @app.middleware("http")
    async def protect(request: Request, call_next):
        if len(password) < 12:
            return JSONResponse({"detail": "Configure FLORA_PASSWORD (mínimo 12 caracteres)."}, status_code=503)
        auth = request.headers.get("authorization", "")
        valid = False
        if auth.lower().startswith("basic "):
            try:
                supplied = base64.b64decode(auth[6:], validate=True)
                expected = (user + ":" + password).encode("utf-8")
                valid = secrets.compare_digest(supplied, expected)
            except (ValueError, UnicodeError):
                pass
        if not valid:
            return JSONResponse({"detail": "Autenticação necessária."}, status_code=401,
                                headers={"WWW-Authenticate": 'Basic realm="FLORA", charset="UTF-8"', "Cache-Control": "no-store"})
        if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
            if request.headers.get("x-flora-request") != "1":
                return JSONResponse({"detail": "Requisição não autorizada."}, status_code=403)
        if request.method == "POST" and request.url.path == "/api/projects":
            try:
                size = int(request.headers.get("content-length", "-1"))
            except ValueError:
                size = -1
            if size < 0:
                return JSONResponse({"detail": "Content-Length obrigatório."}, status_code=411)
            if size > MAX_BYTES + 65536:
                return JSONResponse({"detail": "Limite de 100 MiB por vídeo."}, status_code=413)
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        return response

    def project(row):
        return {**row, "metadata": json.loads(row["metadata"]),
                "video_url": "/api/projects/" + row["id"] + "/video"}

    @app.get("/api/health")
    def health():
        return {"status": "ok", "version": "0.2.0", "ai_available": False}

    @app.get("/api/projects")
    def projects():
        return [project(row) for row in db.list()]

    @app.post("/api/projects", status_code=201)
    def create(title: str = Form(...), consent: bool = Form(...), video: UploadFile = File(...)):
        if not consent:
            raise HTTPException(400, "Confirme a autorização de uso.")
        try:
            content = video.file.read(MAX_BYTES + 1)
            if len(content) > MAX_BYTES:
                raise HTTPException(413, "Limite de 100 MiB por vídeo.")
            pid = db.create(title, video.filename or "", content)
            return project(db.get(pid))
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
        except subprocess.TimeoutExpired as exc:
            raise HTTPException(422, "Tempo de análise do vídeo excedido.") from exc
        except RuntimeError as exc:
            raise HTTPException(503, "FFprobe indisponível.") from exc
        finally:
            video.file.close()

    @app.get("/api/projects/{pid}/video")
    def video(pid: str):
        try:
            path = db.media(pid)
        except KeyError as exc:
            raise HTTPException(404, "Projeto inexistente.") from exc
        if not path.is_file():
            raise HTTPException(404, "Vídeo não encontrado.")
        return FileResponse(path, headers={"Content-Disposition": "inline"})

    @app.delete("/api/projects/{pid}")
    def delete(pid: str):
        try:
            db.delete(pid)
        except KeyError as exc:
            raise HTTPException(404, "Projeto inexistente.") from exc
        except OSError as exc:
            raise HTTPException(500, "Falha ao excluir os arquivos.") from exc
        return {"deleted": True}

    @app.get("/api/diagnostics")
    def diagnostics():
        return diagnose(root)

    if dist.is_dir() and (dist / "index.html").is_file():
        app.mount("/", StaticFiles(directory=dist, html=True), name="frontend")
    else:
        @app.get("/")
        def missing_build():
            return JSONResponse({"detail": "Execute npm install e npm run build em frontend/."}, status_code=503)
    return app


app = create_app()
