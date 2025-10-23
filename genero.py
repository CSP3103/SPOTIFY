from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from database import get_session
from models import Genero, Cancion, Album, Artista 
from crud import create, get_by_id, get_all, update, delete
from sqlalchemy.orm import selectinload

router = APIRouter(prefix="/generos", tags=["Generos"])

@router.post("/")
def crear_genero(genero: Genero, session: Session = Depends(get_session)):
    return create(session, Genero, genero)

@router.get("/")
def listar_generos(session: Session = Depends(get_session)):
    return get_all(session, Genero)

@router.get("/{id}") # ENDPOINT AÑADIDO
def obtener_genero(id: int, session: Session = Depends(get_session)):
    return get_by_id(session, Genero, id)

@router.put("/{id}")
def actualizar_genero(id: int, genero: Genero, session: Session = Depends(get_session)):
    return update(session, Genero, id, genero)

@router.delete("/{id}")
def eliminar_genero(id: int, session: Session = Depends(get_session)):
    return delete(session, Genero, id)

@router.get("/buscar/{nombre}")
def buscar_genero(nombre: str, session: Session = Depends(get_session)):
    # Se añade el filtro Genero.activo == True
    return session.exec(select(Genero).where(Genero.nombre.ilike(f"%{nombre}%"), Genero.activo == True)).all()

@router.get("/detalles/{genero_id}")
def genero_detallado_con_artistas(genero_id: int, session: Session = Depends(get_session)):
    """Muestra todas las canciones asociadas a un género y los artistas principales."""
    
    # 1. Cargar el Género y las Canciones, y anidadamente el Álbum y el Artista Principal
    genero_obj = session.exec(
        select(Genero)
        .where(Genero.id == genero_id, Genero.activo == True)
        .options(
            # Carga las canciones y, anidadamente, el álbum y el artista del álbum
            selectinload(Genero.canciones).selectinload(Cancion.album).selectinload(Album.artista)
        )
    ).first()

    if not genero_obj:
        raise HTTPException(status_code=404, detail="Género no encontrado o inactivo.")

    artistas_principales_unicos = {}
    canciones_list = []

    # 2. Recorrer canciones para extraer Artistas y Canciones
    for cancion in genero_obj.canciones:
        if cancion.activo and cancion.album and cancion.album.artista:
            
            artista = cancion.album.artista
            
            # Guardar el artista único
            if artista.activo and artista.id not in artistas_principales_unicos:
                artistas_principales_unicos[artista.id] = artista.nombre
            
            # Guardar la canción
            canciones_list.append({
                "id": cancion.id,
                "titulo": cancion.titulo,
                "artista_principal": artista.nombre,
                "album": cancion.album.titulo
            })

    return {
        "genero_id": genero_obj.id,
        "nombre_genero": genero_obj.nombre,
        "total_canciones_registradas": len(canciones_list),
        "artistas_principales_encontrados": list(artistas_principales_unicos.values()),
        "canciones_detalles": canciones_list
    }