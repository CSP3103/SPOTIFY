from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from database import get_session
from models import PerfilArtista, Artista, Album
from sqlalchemy.orm import selectinload

router = APIRouter(prefix="/perfiles", tags=["Perfiles de Artista"])

# --- REQUISITO 4: Perfil que se obtiene por el ID del CANTANTE (Artista) ---
@router.get("/artista/{artista_id}")
def obtener_perfil_por_artista_id(artista_id: int, session: Session = Depends(get_session)):
    """Obtiene el PerfilArtista usando el ID del Artista (Foreign Key)."""
    
    perfil = session.exec(
        select(PerfilArtista)
        .where(PerfilArtista.artista_id == artista_id, PerfilArtista.activo == True)
        .options(selectinload(PerfilArtista.artista))
    ).first()
    
    if not perfil:
        raise HTTPException(status_code=404, detail="Perfil de Artista no encontrado o inactivo.")
        
    return perfil


# --- REQUISITO 1: Perfil Completo (Artista + Perfil + Álbumes) ---
@router.get("/completo/{artista_id}")
def obtener_perfil_completo(artista_id: int, session: Session = Depends(get_session)):
    """Obtiene todos los detalles del artista (Perfil, Álbumes y sus Canciones)."""
    
    # Carga anidada profunda: Artista -> Perfil + Artista -> Álbumes -> Canciones
    artista_completo = session.exec(
        select(Artista)
        .where(Artista.id == artista_id, Artista.activo == True)
        .options(
            selectinload(Artista.perfil),
            # Carga los álbumes y, anidadamente, las canciones de cada álbum
            selectinload(Artista.albumes).selectinload(Album.canciones)
        )
    ).first()

    if not artista_completo:
        raise HTTPException(status_code=404, detail="Artista no encontrado o inactivo.")

    total_canciones_registradas = 0
    albumes_list = []

    # Recorrer los álbumes para construir la estructura de respuesta
    for album in artista_completo.albumes:
        if album.activo:
            canciones_activas = [
                {"id": c.id, "titulo": c.titulo, "duracion": c.duracion}
                for c in album.canciones if c.activo
            ]
            total_canciones_registradas += len(canciones_activas)

            albumes_list.append({
                "id": album.id, 
                "titulo": album.titulo, 
                "canciones": canciones_activas,
                "total_canciones_album": len(canciones_activas)
            })
    
    perfil_data = {
        "biografia": artista_completo.perfil.biografia,
        "seguidores": artista_completo.perfil.seguidores
    } if artista_completo.perfil and artista_completo.perfil.activo else {"biografia": "N/A", "seguidores": 0}

    # Construir la respuesta
    return {
        "id": artista_completo.id,
        "nombre": artista_completo.nombre,
        "perfil": perfil_data,
        "resumen_musical": {
            "total_albumes": len(albumes_list),
            "total_canciones_propias": total_canciones_registradas # Solo canciones de sus álbumes
        },
        "albumes_registrados": albumes_list
    }