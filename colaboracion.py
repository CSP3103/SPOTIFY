from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from database import get_session
from models import Colaboracion, Artista, Cancion, Album 
from crud import create, get_all, update, delete
from sqlalchemy.orm import selectinload # Necesario para las consultas detalladas

router = APIRouter(prefix="/colaboraciones", tags=["Colaboraciones"])

@router.post("/")
def crear_colaboracion(colab: Colaboracion, session: Session = Depends(get_session)):
    """Crea una relación de colaboración entre un artista y una canción."""
    return create(session, Colaboracion, colab)

@router.get("/")
def listar_colaboraciones(session: Session = Depends(get_session)):
    """Lista todas las colaboraciones. Ahora usa el get_all flexible."""
    # Se añade selectinload para evitar Lazy Loading al listar
    statement = (
        select(Colaboracion)
        .options(selectinload(Colaboracion.artista), selectinload(Colaboracion.cancion))
    )
    # Usamos session.exec directo porque get_all ahora es más flexible pero no carga relaciones.
    return session.exec(statement).all()

@router.put("/{id}")
def actualizar_colaboracion(id: int, colab: Colaboracion, session: Session = Depends(get_session)):
    """Modifica una colaboración existente por su ID. Funciona con el CRUD corregido."""
    return update(session, Colaboracion, id, colab)

@router.delete("/{id}")
def eliminar_colaboracion(id: int, session: Session = Depends(get_session)):
    """Elimina una colaboración específica. Ahora usa la eliminación física en CRUD."""
    return delete(session, Colaboracion, id)

# --- CONSULTA DETALLADA (Artista Principal + Colaboradores) ---
@router.get("/detalles/cancion/{cancion_id}")
def colaboracion_detallada_por_cancion(cancion_id: int, session: Session = Depends(get_session)):
    """
    Muestra el artista principal de la canción (del álbum) y los artistas colaboradores.
    """
    
    # Cargar la Canción y su jerarquía (Album -> Artista)
    cancion_obj = session.exec(
        select(Cancion)
        .where(Cancion.id == cancion_id, Cancion.activo == True)
        .options(selectinload(Cancion.album).selectinload(Album.artista))
    ).first()

    if not cancion_obj:
        raise HTTPException(status_code=404, detail="Canción no encontrada o inactiva.")

    # Obtener el artista principal del álbum
    artista_principal_nombre = "Desconocido"
    if cancion_obj.album and cancion_obj.album.artista and cancion_obj.album.artista.activo:
        artista_principal_nombre = cancion_obj.album.artista.nombre

    # Obtener los artistas colaboradores (M:N)
    colaboraciones = session.exec(
        select(Colaboracion)
        .where(Colaboracion.cancion_id == cancion_id)
        .options(selectinload(Colaboracion.artista))
    ).all()
    
    colaboradores_list = [
        {"id": c.artista.id, "nombre": c.artista.nombre} 
        for c in colaboraciones if c.artista and c.artista.activo
    ]
    
    return {
        "cancion_id": cancion_obj.id,
        "titulo_cancion": cancion_obj.titulo,
        "artista_principal_album": artista_principal_nombre,
        "colaboradores": colaboradores_list
    }