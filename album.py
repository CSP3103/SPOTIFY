from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from database import get_session
from models import Album, Cancion, Genero, Artista # Importamos Cancion, Genero y Artista
from crud import create, get_all, update, delete, get_by_id
from sqlalchemy.orm import selectinload # Necesario para la carga anidada

router = APIRouter(prefix="/albumes", tags=["Albumes"])

@router.post("/")
def crear_album(album: Album, session: Session = Depends(get_session)):
    return create(session, Album, album)

@router.get("/")
def listar_albumes(session: Session = Depends(get_session)):
    # Añadido filtro activo == True y carga Artista
    statement = select(Album).where(Album.activo == True).options(selectinload(Album.artista))
    return session.exec(statement).all()
    
@router.get("/{id}")
def obtener_album(id: int, session: Session = Depends(get_session)):
    # Añadido get_by_id (asumiendo que lo necesitas)
    return get_by_id(session, Album, id)

@router.put("/{id}")
def actualizar_album(id: int, album: Album, session: Session = Depends(get_session)):
    return update(session, Album, id, album)

@router.delete("/{id}")
def eliminar_album(id: int, session: Session = Depends(get_session)):
    return delete(session, Album, id)

@router.get("/buscar/{titulo}")
def buscar_album(titulo: str, session: Session = Depends(get_session)):
    # Añadido filtro activo == True
    return session.exec(select(Album).where(Album.titulo.ilike(f"%{titulo}%"), Album.activo == True)).all()

# --- NUEVA FUNCIONALIDAD: CONSULTAR ALBUM Y CANCIONES ---
@router.get("/completo/{id}")
def obtener_album_completo(id: int, session: Session = Depends(get_session)):
    """Consulta un álbum por ID y muestra su lista de canciones activas."""
    
    # Carga anidada: Album -> Canciones y Artista
    album_completo = session.exec(
        select(Album)
        .where(Album.id == id, Album.activo == True)
        # Carga Canciones y, anidadamente, el Género de cada Canción
        .options(selectinload(Album.canciones).selectinload(Cancion.genero), selectinload(Album.artista))
    ).first()

    if not album_completo:
        raise HTTPException(status_code=404, detail="Álbum no encontrado o inactivo.")

    # Formatea las canciones para la respuesta
    canciones_activas = [
        {
            "id": c.id, 
            "titulo": c.titulo, 
            "duracion": c.duracion, 
            "genero": c.genero.nombre if c.genero else "Desconocido"
        } 
        for c in album_completo.canciones if c.activo
    ]

    return {
        "id": album_completo.id,
        "titulo": album_completo.titulo,
        "artista_principal": album_completo.artista.nombre if album_completo.artista else "Desconocido",
        "canciones": canciones_activas,
        "total_canciones": len(canciones_activas),
        "activo": album_completo.activo
    }