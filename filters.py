from sqlmodel import Session, select
from fastapi import Depends
from database import get_session
from models import Artista, Cancion, Album

def artistas_por_pais(pais_id: int, session: Session = Depends(get_session)):
    return session.exec(select(Artista).where(Artista.pais_id == pais_id, Artista.activo == True)).all()

def canciones_por_album(album_id: int, session: Session = Depends(get_session)):
    return session.exec(select(Cancion).where(Cancion.album_id == album_id, Cancion.activo == True)).all()

def albumes_por_artista(artista_id: int, session: Session = Depends(get_session)):
    return session.exec(select(Album).where(Album.artista_id == artista_id, Album.activo == True)).all()
