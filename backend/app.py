"""
API REST del gestor de tareas (FastAPI).

Ejecutar desde la carpeta raíz del proyecto:
    uvicorn backend.app:app --reload

Interfaz:       http://localhost:8000
Documentación:  http://localhost:8000/docs
"""

from datetime import date, timedelta
from pathlib import Path
from typing import List, Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles

from .gestor import GestorTareas, TareaDuplicada, TareaNoEncontrada
from .modelos import ResultadoBusqueda, Tarea, TareaActualizacion

app = FastAPI(
    title="Gestor de Tareas — Heap + AVL",
    description="Cola de prioridad con montículo binario e indexación con árbol AVL.",
    version="1.0.0",
)

gestor = GestorTareas()


# -------------------------------------------------------------------- #
# Tareas
# -------------------------------------------------------------------- #
@app.get("/api/tareas", response_model=List[Tarea], tags=["Tareas"])
def listar_tareas(orden: Literal["prioridad", "id"] = Query("prioridad")):
    """Lista las tareas ordenadas por prioridad (heap) o por id (recorrido inorden del AVL)."""
    if orden == "id":
        return gestor.listar_por_id()
    return gestor.listar_por_prioridad()


@app.post("/api/tareas", response_model=Tarea, status_code=201, tags=["Tareas"])
def agregar_tarea(tarea: Tarea):
    """Inserta la tarea en el montículo y en el árbol AVL."""
    try:
        return gestor.agregar(tarea)
    except TareaDuplicada as e:
        raise HTTPException(409, str(e))


@app.get("/api/tareas/prioritaria", response_model=Tarea, tags=["Cola de prioridad"])
def ver_mas_prioritaria():
    """Consulta (sin sacar) la tarea más urgente: la raíz del montículo."""
    tarea = gestor.mas_prioritaria()
    if tarea is None:
        raise HTTPException(404, "No hay tareas pendientes")
    return tarea


@app.post("/api/tareas/prioritaria/completar", response_model=Tarea, tags=["Cola de prioridad"])
def completar_mas_prioritaria():
    """Extrae la tarea más urgente del montículo y la elimina del AVL."""
    try:
        return gestor.completar_mas_prioritaria()
    except TareaNoEncontrada as e:
        raise HTTPException(404, str(e))


@app.get("/api/tareas/{id_tarea}", response_model=ResultadoBusqueda, tags=["Índice AVL"])
def buscar_tarea(id_tarea: int):
    """Busca una tarea por id en el árbol AVL e informa cuántos nodos visitó."""
    try:
        tarea, pasos = gestor.buscar_con_pasos(id_tarea)
    except TareaNoEncontrada as e:
        raise HTTPException(404, str(e))
    return ResultadoBusqueda(
        tarea=tarea, comparaciones=pasos, altura_arbol=gestor.estado_estructuras()["avl"]["altura"]
    )


@app.patch("/api/tareas/{id_tarea}", response_model=Tarea, tags=["Tareas"])
def actualizar_tarea(id_tarea: int, cambios: TareaActualizacion):
    """Modifica una tarea; si cambia la prioridad o la fecha, se reubica en el montículo."""
    try:
        return gestor.actualizar(id_tarea, cambios.model_dump())
    except TareaNoEncontrada as e:
        raise HTTPException(404, str(e))


@app.delete("/api/tareas/{id_tarea}", response_model=Tarea, tags=["Tareas"])
def completar_tarea(id_tarea: int):
    """Marca una tarea como completada: la elimina del montículo y del AVL."""
    try:
        return gestor.completar(id_tarea)
    except TareaNoEncontrada as e:
        raise HTTPException(404, str(e))


# -------------------------------------------------------------------- #
# Estructuras y utilidades
# -------------------------------------------------------------------- #
@app.get("/api/estructuras", tags=["Estructuras"])
def ver_estructuras():
    """Estado interno del AVL (árbol, altura, rotaciones) y del montículo (arreglo)."""
    return gestor.estado_estructuras()


@app.post("/api/demo", response_model=List[Tarea], tags=["Utilidades"])
def cargar_demo():
    """Reinicia el sistema y carga tareas de ejemplo (incluye las del enunciado)."""
    gestor.reiniciar()
    hoy = date.today()
    ejemplos = [
        (101, "Estudiar para el examen", "alta", 2),
        (102, "Comprar útiles escolares", "media", 5),
        (103, "Revisar correos electrónicos", "baja", 1),
        (104, "Entregar proyecto de ADA", "alta", 7),
        (105, "Pagar servicios", "media", 3),
        (106, "Llamar al médico", "alta", 1),
        (107, "Organizar escritorio", "baja", 10),
    ]
    for id_, desc, prio, dias in ejemplos:
        gestor.agregar(
            Tarea(id=id_, descripcion=desc, prioridad=prio, fecha_vencimiento=hoy + timedelta(days=dias))
        )
    return gestor.listar_por_prioridad()


@app.post("/api/reiniciar", status_code=204, tags=["Utilidades"])
def reiniciar():
    """Borra todas las tareas."""
    gestor.reiniciar()


# -------------------------------------------------------------------- #
# Frontend (se sirve desde el mismo servidor: no hace falta configurar CORS)
# Debe ir AL FINAL para no tapar las rutas /api/...
# -------------------------------------------------------------------- #
FRONTEND = Path(__file__).resolve().parent.parent / "frontend"
app.mount("/", StaticFiles(directory=FRONTEND, html=True), name="frontend")
