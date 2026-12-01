"""Modelos de datos (validados automáticamente por Pydantic / FastAPI)."""

from datetime import date
from typing import Literal, Optional

from pydantic import BaseModel, Field

Prioridad = Literal["baja", "media", "alta"]

# Valor numérico de cada prioridad (mayor = más urgente)
VALOR_PRIORIDAD = {"baja": 1, "media": 2, "alta": 3}


class Tarea(BaseModel):
    id: int = Field(..., ge=1, description="Identificador único de la tarea")
    descripcion: str = Field(..., min_length=1, max_length=200)
    prioridad: Prioridad
    fecha_vencimiento: date


class TareaActualizacion(BaseModel):
    """Campos que se pueden modificar de una tarea (todos opcionales)."""

    descripcion: Optional[str] = Field(None, min_length=1, max_length=200)
    prioridad: Optional[Prioridad] = None
    fecha_vencimiento: Optional[date] = None


class ResultadoBusqueda(BaseModel):
    tarea: Tarea
    comparaciones: int = Field(..., description="Nodos del AVL visitados en la búsqueda")
    altura_arbol: int
