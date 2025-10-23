from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List

class Pais(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str
    activo: bool = Field(default=True)
    artistas: List["Artista"] = Relationship(back_populates="pais")

class Genero(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str
    activo: bool = Field(default=True)
    canciones: List["Cancion"] = Relationship(back_populates="genero")

class Artista(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str
    pais_id: Optional[int] = Field(default=None, foreign_key="pais.id")
    activo: bool = Field(default=True)
    pais: Optional[Pais] = Relationship(back_populates="artistas")
    perfil: Optional["PerfilArtista"] = Relationship(back_populates="artista")
    albumes: List["Album"] = Relationship(back_populates="artista")
    colaboraciones: List["Colaboracion"] = Relationship(back_populates="artista")

class PerfilArtista(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    artista_id: int = Field(foreign_key="artista.id", unique=True)
    biografia: str
    seguidores: int = Field(default=0)
    activo: bool = Field(default=True)
    artista: Optional[Artista] = Relationship(back_populates="perfil")

class Album(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    titulo: str
    artista_id: Optional[int] = Field(default=None, foreign_key="artista.id")
    activo: bool = Field(default=True)
    artista: Optional[Artista] = Relationship(back_populates="albumes")
    canciones: List["Cancion"] = Relationship(back_populates="album")

class Cancion(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    titulo: str
    duracion: int
    album_id: Optional[int] = Field(default=None, foreign_key="album.id")
    genero_id: Optional[int] = Field(default=None, foreign_key="genero.id")
    activo: bool = Field(default=True)
    album: Optional[Album] = Relationship(back_populates="canciones")
    genero: Optional[Genero] = Relationship(back_populates="canciones")
    colaboradores: List["Colaboracion"] = Relationship(back_populates="cancion")

class Colaboracion(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    artista_id: Optional[int] = Field(default=None, foreign_key="artista.id")
    cancion_id: Optional[int] = Field(default=None, foreign_key="cancion.id")
    artista: Optional[Artista] = Relationship(back_populates="colaboraciones")
    cancion: Optional[Cancion] = Relationship(back_populates="colaboradores")
