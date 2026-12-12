"""
Gestor de tareas: coordina el montículo (prioridad) y el árbol AVL (índice por id).

Toda tarea vive en las dos estructuras a la vez:
  - el MONTÍCULO responde "¿cuál es la tarea más urgente?"
  - el AVL responde "¿dónde está la tarea con id X?"

Criterio de prioridad (de más a menos urgente):
  1. prioridad alta > media > baja
  2. si empatan, la que vence primero
  3. si siguen empatadas, la que se agregó primero
"""

from .estructuras import ArbolAVL, MonticuloBinario
from .modelos import VALOR_PRIORIDAD, Tarea


class TareaDuplicada(Exception):
    pass


class TareaNoEncontrada(Exception):
    pass


class GestorTareas:
    def __init__(self):
        self._avl = ArbolAVL()
        self._orden_llegada = {}  # id -> número de inserción (desempate final)
        self._contador = 0
        self._heap = MonticuloBinario(
            clave=self._clave,
            identificador=lambda t: t.id
        )

    def obtener_altura_avl(self):
        """Retorna la altura actual del árbol AVL."""
        return self._avl.altura()

    def _clave(self, tarea):
        # min-heap: la clave más pequeña sale primero
        return (
            -VALOR_PRIORIDAD[tarea.prioridad],
            tarea.fecha_vencimiento,
            self._orden_llegada[tarea.id],
        )

    def __len__(self):
        return len(self._avl)

    # ---------------------------------------------------------------- #
    # Operaciones del sistema
    # ---------------------------------------------------------------- #

    def agregar(self, tarea: Tarea) -> Tarea:
        """Inserta la tarea en el AVL y en el montículo."""
        if tarea.id in self._avl:
            raise TareaDuplicada(f"Ya existe una tarea con id {tarea.id}")

        nuevo_orden = self._contador + 1
        self._orden_llegada[tarea.id] = nuevo_orden

        try:
            self._avl.insertar(tarea.id, tarea)
            self._heap.insertar(tarea)
        except Exception:
            if tarea.id in self._avl:
                self._avl.eliminar(tarea.id)

            if self._heap.contiene(tarea.id):
                self._heap.eliminar(tarea.id)

            self._orden_llegada.pop(tarea.id, None)
            raise

        self._contador = nuevo_orden
        return tarea

    def buscar(self, id_tarea: int) -> Tarea:
        tarea = self._avl.buscar(id_tarea)
        if tarea is None:
            raise TareaNoEncontrada(f"No existe la tarea con id {id_tarea}")
        return tarea

    def buscar_con_pasos(self, id_tarea: int):
        tarea, pasos = self._avl.buscar_con_pasos(id_tarea)
        if tarea is None:
            raise TareaNoEncontrada(f"No existe la tarea con id {id_tarea}")
        return tarea, pasos

    def mas_prioritaria(self):
        """La tarea más urgente, sin sacarla (None si no hay tareas)."""
        return self._heap.ver_tope()

    def completar_mas_prioritaria(self) -> Tarea:
        """Extrae la tarea más urgente del montículo y la quita del AVL."""
        if self._heap.esta_vacio():
            raise TareaNoEncontrada("No hay tareas pendientes")
        tarea = self._heap.extraer()
        self._avl.eliminar(tarea.id)
        del self._orden_llegada[tarea.id]
        return tarea

    def completar(self, id_tarea: int) -> Tarea:
        """Completa (elimina) una tarea cualquiera por su id."""
        if id_tarea not in self._avl:
            raise TareaNoEncontrada(f"No existe la tarea con id {id_tarea}")
        tarea = self._heap.eliminar(id_tarea)
        self._avl.eliminar(id_tarea)
        del self._orden_llegada[id_tarea]
        return tarea

    def actualizar(self, id_tarea: int, cambios: dict) -> Tarea:
        """Modifica descripción, prioridad y/o fecha y reubica la tarea en el heap."""
        actual = self.buscar(id_tarea)
        cambios = {k: v for k, v in cambios.items() if v is not None}
        nueva = actual.model_copy(update=cambios)
        self._avl.actualizar(id_tarea, nueva)
        self._heap.actualizar(nueva)
        return nueva

    def reiniciar(self):
        self.__init__()

    # ---------------------------------------------------------------- #
    # Listados y estado interno
    # ---------------------------------------------------------------- #
    def listar_por_id(self):
        return self._avl.inorden()

    def listar_por_prioridad(self):
        # Ordena una copia: no modifica el montículo real
        return sorted(self._heap.como_lista(), key=self._clave)

    def estado_estructuras(self):
        """Foto de las dos estructuras para dibujarlas en la interfaz."""
        resumen = lambda t: {"id": t.id, "prioridad": t.prioridad}
        return {
            "total": len(self),
            "avl": {
                "arbol": self._avl.a_dict(resumen),
                "altura": self._avl.altura(),
                "rotaciones": self._avl.rotaciones,
                "valido": self._avl.es_avl(),
            },
            "heap": {
                "arreglo": [resumen(t) for t in self._heap.como_lista()],
                "valido": self._heap.es_valido(),
            },
        }