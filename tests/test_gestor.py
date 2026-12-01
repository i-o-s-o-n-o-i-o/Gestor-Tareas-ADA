"""Pruebas del gestor (heap + AVL juntos) y de la API."""

from datetime import date

import pytest
from fastapi.testclient import TestClient

from backend.app import app
from backend.gestor import GestorTareas, TareaDuplicada, TareaNoEncontrada
from backend.modelos import Tarea


def tarea(id_, prio, fecha="2026-12-10", desc=None):
    return Tarea(id=id_, descripcion=desc or f"Tarea {id_}", prioridad=prio,
                 fecha_vencimiento=date.fromisoformat(fecha))


def test_ejemplo_del_enunciado():
    g = GestorTareas()
    g.agregar(tarea(101, "alta", desc="Estudiar para el examen"))
    g.agregar(tarea(102, "media", desc="Comprar útiles escolares"))
    g.agregar(tarea(103, "baja", desc="Revisar correos electrónicos"))

    assert g.mas_prioritaria().id == 101
    assert g.buscar(102).descripcion == "Comprar útiles escolares"

    completada = g.completar_mas_prioritaria()
    assert completada.id == 101
    with pytest.raises(TareaNoEncontrada):
        g.buscar(101)
    assert len(g) == 2


def test_desempate_por_fecha_y_llegada():
    g = GestorTareas()
    g.agregar(tarea(1, "alta", "2026-12-20"))
    g.agregar(tarea(2, "alta", "2026-12-05"))
    g.agregar(tarea(3, "alta", "2026-12-05"))
    g.agregar(tarea(4, "media", "2026-12-01"))
    assert [t.id for t in g.listar_por_prioridad()] == [2, 3, 1, 4]


def test_completar_por_id_actualiza_ambas_estructuras():
    g = GestorTareas()
    for i, p in [(1, "baja"), (2, "alta"), (3, "media")]:
        g.agregar(tarea(i, p))
    g.completar(3)
    estado = g.estado_estructuras()
    assert estado["total"] == 2
    assert estado["avl"]["valido"] and estado["heap"]["valido"]
    assert [t.id for t in g.listar_por_id()] == [1, 2]


def test_actualizar_prioridad_reordena():
    g = GestorTareas()
    g.agregar(tarea(1, "alta"))
    g.agregar(tarea(2, "baja"))
    g.actualizar(2, {"prioridad": "alta", "fecha_vencimiento": date(2026, 12, 1)})
    assert g.mas_prioritaria().id == 2


def test_duplicado():
    g = GestorTareas()
    g.agregar(tarea(1, "alta"))
    with pytest.raises(TareaDuplicada):
        g.agregar(tarea(1, "baja"))


# ---------------------------------- API ---------------------------------- #
def test_api_flujo_completo():
    c = TestClient(app)
    c.post("/api/reiniciar")
    nueva = {"id": 7, "descripcion": "Probar API", "prioridad": "alta", "fecha_vencimiento": "2026-12-15"}
    assert c.post("/api/tareas", json=nueva).status_code == 201
    assert c.post("/api/tareas", json=nueva).status_code == 409  # duplicada
    assert c.post("/api/tareas", json={**nueva, "id": 8, "prioridad": "urgente"}).status_code == 422

    r = c.get("/api/tareas/7").json()
    assert r["tarea"]["descripcion"] == "Probar API" and r["comparaciones"] == 1

    assert c.get("/api/tareas/prioritaria").json()["id"] == 7
    assert c.patch("/api/tareas/7", json={"prioridad": "baja"}).json()["prioridad"] == "baja"
    assert c.post("/api/tareas/prioritaria/completar").json()["id"] == 7
    assert c.get("/api/tareas/7").status_code == 404
    assert c.get("/").status_code == 200  # el frontend se sirve


def test_api_demo():
    c = TestClient(app)
    tareas = c.post("/api/demo").json()
    assert len(tareas) == 7
    assert tareas[0]["prioridad"] == "alta"
    estado = c.get("/api/estructuras").json()
    assert estado["avl"]["valido"] and estado["heap"]["valido"]
