from fastapi import FastAPI
from database import init_db
from pais import router as pais_router
from artista import router as artista_router
from album import router as album_router
from cancion import router as cancion_router
from genero import router as genero_router
from colaboracion import router as colaboracion_router
from reports import router as reportes_router
from perfilArtista import router as perfilArtista_router # << Importación de PerfilArtista

app = FastAPI(title="Spotify CRUD - 67001594")

@app.on_event("startup")
def startup():
    init_db()

# Registrar routers
app.include_router(pais_router)
app.include_router(artista_router)
app.include_router(album_router)
app.include_router(cancion_router)
app.include_router(genero_router)
app.include_router(colaboracion_router)
app.include_router(reportes_router)
app.include_router(perfilArtista_router) # << Registro de PerfilArtista

@app.get("/")
def home():
    return {"mensaje": "API Spotify funcionando correctamente "}