from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from database import get_session
from models import Cancion
from crud import create, get_all, update, delete, get_by_id # Se añade get_by_id

router = APIRouter(prefix="/canciones", tags=["Canciones"])

@router.post("/")
def crear_cancion(cancion: Cancion, session: Session = Depends(get_session)):
    return create(session, Cancion, cancion)

@router.get("/")
def listar_canciones(session: Session = Depends(get_session)):
    return get_all(session, Cancion)

@router.get("/{id}") # ENDPOINT AÑADIDO
def obtener_cancion(id: int, session: Session = Depends(get_session)):
    return get_by_id(session, Cancion, id)

@router.put("/{id}")
def actualizar_cancion(id: int, cancion: Cancion, session: Session = Depends(get_session)):
    return update(session, Cancion, id, cancion)

@router.delete("/{id}")
def eliminar_cancion(id: int, session: Session = Depends(get_session)):
    return delete(session, Cancion, id)

@router.get("/buscar/{titulo}")
def buscar_cancion(titulo: str, session: Session = Depends(get_session)):
    # Se añade el filtro Cancion.activo == True
    return session.exec(select(Cancion).where(Cancion.titulo.ilike(f"%{titulo}%"), Cancion.activo == True)).all()