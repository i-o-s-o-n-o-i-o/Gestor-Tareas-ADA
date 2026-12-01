"""Pruebas del árbol AVL: PRUEBA DE INDEXACIÓN y PRUEBA DE EQUILIBRIO."""

import math
import random
import time

import pytest

from backend.estructuras import ArbolAVL


def altura_maxima_avl(n):
    # Cota teórica de la altura de un AVL con n nodos: ~1.44 · log2(n + 2)
    return 1.4405 * math.log2(n + 2)


# --------------------------- Prueba de equilibrio -------------------------- #
@pytest.mark.parametrize("n", [100, 1_000, 10_000])
def test_equilibrio_secuencia_ascendente(n):
    """Una secuencia ordenada desbalancearía un BST normal (altura n); el AVL no."""
    avl = ArbolAVL()
    for i in range(1, n + 1):
        avl.insertar(i, f"tarea {i}")
    assert avl.es_avl()
    assert avl.rotaciones > 0
    assert avl.altura() <= altura_maxima_avl(n)
    print(f"\n  n={n}: altura AVL={avl.altura()} (un BST sin balancear tendría {n})")


def test_equilibrio_secuencia_descendente():
    avl = ArbolAVL()
    for i in range(1000, 0, -1):
        avl.insertar(i, None)
    assert avl.es_avl()
    assert avl.altura() <= altura_maxima_avl(1000)


@pytest.mark.parametrize(
    "secuencia, caso",
    [([30, 20, 10], "LL"), ([10, 20, 30], "RR"), ([30, 10, 20], "LR"), ([10, 30, 20], "RL")],
)
def test_los_cuatro_casos_de_rotacion(secuencia, caso):
    avl = ArbolAVL()
    for k in secuencia:
        avl.insertar(k, None)
    # en los cuatro casos el 20 debe terminar como raíz con 10 y 30 de hijos
    assert avl.raiz.clave == 20, caso
    assert avl.raiz.izq.clave == 10 and avl.raiz.der.clave == 30
    assert avl.altura() == 2


def test_eliminacion_mantiene_equilibrio():
    avl = ArbolAVL()
    claves = list(range(1, 2001))
    for k in claves:
        avl.insertar(k, k)
    random.Random(3).shuffle(claves)
    for k in claves[:1500]:
        assert avl.eliminar(k) == k
        assert avl.es_avl()
    assert len(avl) == 500
    assert [v for v in avl.inorden()] == sorted(claves[1500:])


# --------------------------- Prueba de indexación -------------------------- #
def test_indexacion_busquedas_aleatorias():
    """Buscar elementos aleatorios y confirmar que son O(log n)."""
    n = 50_000
    avl = ArbolAVL()
    ids = random.Random(1).sample(range(1, 10 * n), n)
    for i in ids:
        avl.insertar(i, {"id": i})

    rnd = random.Random(2)
    max_pasos = 0
    inicio = time.perf_counter()
    for _ in range(10_000):
        objetivo = rnd.choice(ids)
        valor, pasos = avl.buscar_con_pasos(objetivo)
        assert valor["id"] == objetivo
        max_pasos = max(max_pasos, pasos)
    duracion = time.perf_counter() - inicio

    # ninguna búsqueda recorre más nodos que la altura del árbol
    assert max_pasos <= avl.altura() <= altura_maxima_avl(n)
    print(
        f"\n  {n} elementos, altura {avl.altura()}: 10.000 búsquedas en {duracion * 1000:.1f} ms "
        f"(máx. {max_pasos} nodos visitados por búsqueda)"
    )


def test_buscar_inexistente():
    avl = ArbolAVL()
    for k in [5, 3, 8]:
        avl.insertar(k, k)
    assert avl.buscar(99) is None
    assert 99 not in avl


def test_clave_duplicada():
    avl = ArbolAVL()
    avl.insertar(1, "a")
    with pytest.raises(KeyError):
        avl.insertar(1, "b")
