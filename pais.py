from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from database import get_session
from models import Pais
from crud import create, get_all, update, delete, get_by_id # Se añade get_by_id

router = APIRouter(prefix="/paises", tags=["Paises"])

@router.post("/")
def crear_pais(pais: Pais, session: Session = Depends(get_session)):
    return create(session, Pais, pais)

@router.get("/")
def listar_paises(session: Session = Depends(get_session)):
    return get_all(session, Pais)

@router.get("/{id}") # ENDPOINT AÑADIDO
def obtener_pais(id: int, session: Session = Depends(get_session)):
    return get_by_id(session, Pais, id)

@router.put("/{id}")
def actualizar_pais(id: int, pais: Pais, session: Session = Depends(get_session)):
    return update(session, Pais, id, pais)

@router.delete("/{id}")
def eliminar_pais(id: int, session: Session = Depends(get_session)):
    return delete(session, Pais, id)

@router.get("/buscar/{nombre}")
def buscar_pais(nombre: str, session: Session = Depends(get_session)):
    # Se añade el filtro Pais.activo == True
    return session.exec(select(Pais).where(Pais.nombre.ilike(f"%{nombre}%"), Pais.activo == True)).all()