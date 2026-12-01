"""Pruebas del montículo binario: PRUEBA DE INSERCIÓN y PRUEBA DE ELIMINACIÓN."""

import random

import pytest

from backend.estructuras import MonticuloBinario


def nuevo_heap():
    # elementos de prueba: (id, prioridad); menor prioridad numérica sale primero
    return MonticuloBinario(clave=lambda e: e[1], identificador=lambda e: e[0])


# --------------------------- Prueba de inserción --------------------------- #
def test_insercion_orden_de_extraccion():
    """Ingresar tareas con distintas prioridades y verificar el orden de extracción."""
    h = nuevo_heap()
    prioridades = [5, 3, 8, 1, 9, 2, 7]
    for i, p in enumerate(prioridades):
        h.insertar((i, p))
        assert h.es_valido()

    extraidas = [h.extraer()[1] for _ in range(len(prioridades))]
    assert extraidas == sorted(prioridades)
    assert h.esta_vacio()


def test_insercion_aleatoria_masiva():
    h = nuevo_heap()
    valores = random.Random(42).sample(range(10_000), 2_000)
    for i, v in enumerate(valores):
        h.insertar((i, v))
    assert h.es_valido()
    assert [h.extraer()[1] for _ in valores] == sorted(valores)


def test_ver_tope_no_extrae():
    h = nuevo_heap()
    h.insertar((1, 10))
    h.insertar((2, 4))
    assert h.ver_tope() == (2, 4)
    assert len(h) == 2


def test_id_duplicado():
    h = nuevo_heap()
    h.insertar((1, 10))
    with pytest.raises(ValueError):
        h.insertar((1, 3))


# -------------------------- Prueba de eliminación -------------------------- #
def test_eliminacion_mantiene_estructura():
    """Extraer elementos y comprobar que la propiedad del montículo se conserva."""
    h = nuevo_heap()
    rnd = random.Random(7)
    for i in range(300):
        h.insertar((i, rnd.randint(1, 50)))

    anterior = -1
    while not h.esta_vacio():
        _, p = h.extraer()
        assert p >= anterior  # nunca sale algo más prioritario después
        assert h.es_valido()
        anterior = p


def test_eliminar_elemento_arbitrario():
    """Completar una tarea que no está en la raíz."""
    h = nuevo_heap()
    for i, p in enumerate([4, 8, 1, 6, 3, 9, 2]):
        h.insertar((i, p))
    eliminado = h.eliminar(3)  # id 3 tiene prioridad 6
    assert eliminado == (3, 6)
    assert not h.contiene(3)
    assert h.es_valido()
    assert [h.extraer()[1] for _ in range(len(h))] == [1, 2, 3, 4, 8, 9]


def test_actualizar_prioridad():
    h = nuevo_heap()
    for i, p in enumerate([5, 6, 7, 8]):
        h.insertar((i, p))
    h.actualizar((3, 1))  # el último pasa a ser el más prioritario
    assert h.ver_tope() == (3, 1)
    h.actualizar((3, 100))  # y ahora el menos prioritario
    assert h.es_valido()
    assert h.ver_tope() == (0, 5)


def test_extraer_vacio():
    with pytest.raises(IndexError):
        nuevo_heap().extraer()
