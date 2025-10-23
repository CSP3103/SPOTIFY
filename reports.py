from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from database import get_session
from models import Artista, Album, Cancion, Genero, Pais 
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from io import BytesIO
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import selectinload # IMPORTANTE: Para evitar errores de Lazy Loading

router = APIRouter(prefix="/reportes", tags=["Reportes"])

# Función de ayuda para dibujar la tabla (CON LA CORRECCIÓN DE LA FUENTE)
def dibujar_tabla(pdf, encabezados, filas, y_inicial):
    x_inicial = 50
    ancho_col = 140
    y = y_inicial
    # CORRECCIÓN DE KEYERROR: Se usa "Helvetica-Bold"
    pdf.setFont("Helvetica-Bold", 11) 
    for i, enc in enumerate(encabezados):
        pdf.drawString(x_inicial + i * ancho_col, y, enc)
    y -= 20
    pdf.setFont("Helvetica", 10)
    for fila in filas:
        if y < 50:
            pdf.showPage()
            y = 750
        
        for i, celda in enumerate(fila):
            # Aseguramos que el contenido es string
            pdf.drawString(x_inicial + i * ancho_col, y, str(celda))
        y -= 15
    return y

@router.get("/general")
def reporte_general(session: Session = Depends(get_session)):
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    pdf.setTitle("Reporte General Spotify")

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(180, 780, "🎧 Reporte Básico de Entidades")

    # --- Artistas (CORRECCIÓN: selectinload Artista.pais) ---
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, 740, "👤 Artistas")
    # Carga la relación 'pais' para que a.pais.nombre no de error
    artistas = session.exec(select(Artista).options(selectinload(Artista.pais))).all() 
    filas = [[a.id, a.nombre, a.pais.nombre if a.pais else "-", "Activo" if a.activo else "Inactivo"] for a in artistas if a.activo]
    y = dibujar_tabla(pdf, ["ID", "Artista", "País", "Estado"], filas, 720)


    # --- Álbumes (CORRECCIÓN: selectinload Album.artista y sin al.anio) ---
    pdf.showPage()
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, 760, "💿 Álbumes")
    # Carga la relación 'artista' para que al.artista.nombre no de error
    albumes = session.exec(select(Album).options(selectinload(Album.artista))).all()
    # CORRECCIÓN CRUCIAL: Se elimina 'al.anio'
    filas = [[al.id, al.titulo, al.artista.nombre if al.artista else "-", "N/A", "Activo" if al.activo else "Inactivo"] for al in albumes if al.activo]
    y = dibujar_tabla(pdf, ["ID", "Título", "Artista", "Año (N/A)", "Estado"], filas, 740)

    # --- Canciones (CORRECCIÓN: selectinload Cancion.album) ---
    pdf.showPage()
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, 760, "🎵 Canciones")
    # Carga la relación 'album' para que c.album.titulo no de error
    canciones = session.exec(select(Cancion).options(selectinload(Cancion.album))).all() 
    filas = [[c.id, c.titulo, c.album.titulo if c.album else "-", c.duracion, "Activo" if c.activo else "Inactivo"] for c in canciones if c.activo]
    y = dibujar_tabla(pdf, ["ID", "Título", "Álbum", "Duración", "Estado"], filas, 740)
    
    
    # --- Resumen general ---
    pdf.save()
    buffer.seek(0)
    return StreamingResponse(buffer, media_type="application/pdf", headers={
        "Content-Disposition": "inline; filename=reporte_general.pdf"
    })