"""
Montículo binario (min-heap) implementado desde cero.

El elemento con la clave MENOR queda siempre en la raíz (índice 0).
Para una cola de prioridad donde "alta" va primero, el gestor usa una
clave como (-prioridad, fecha, orden), así la tarea más urgente es la menor.

Además del arreglo, se guarda un diccionario  id -> posición  en el arreglo.
Eso permite eliminar o actualizar un elemento cualquiera (no solo la raíz)
en O(log n), algo necesario para "completar" una tarea que no es la primera.

Complejidades:
    insertar      O(log n)
    extraer       O(log n)
    ver_tope      O(1)
    eliminar(id)  O(log n)
    actualizar    O(log n)
"""


class MonticuloBinario:
    def __init__(self, clave, identificador):
        """
        clave:         función elemento -> valor comparable (menor = más prioritario)
        identificador: función elemento -> id único (para el mapa de posiciones)
        """
        self._datos = []
        self._pos = {}
        self._clave = clave
        self._id = identificador

    # ------------------------------------------------------------------ #
    # Consultas
    # ------------------------------------------------------------------ #
    def __len__(self):
        return len(self._datos)

    def esta_vacio(self):
        return len(self._datos) == 0

    def contiene(self, identificador):
        return identificador in self._pos

    def ver_tope(self):
        """Devuelve el elemento más prioritario sin sacarlo (None si está vacío)."""
        return self._datos[0] if self._datos else None

    def como_lista(self):
        """Copia del arreglo interno (útil para visualizar el heap)."""
        return list(self._datos)

    # ------------------------------------------------------------------ #
    # Modificaciones
    # ------------------------------------------------------------------ #
    def insertar(self, elemento):
        ident = self._id(elemento)
        if ident in self._pos:
            raise ValueError(f"El elemento con id {ident} ya está en el montículo")
        self._datos.append(elemento)
        self._pos[ident] = len(self._datos) - 1
        self._subir(len(self._datos) - 1)

    def extraer(self):
        """Saca y devuelve el elemento más prioritario."""
        if not self._datos:
            raise IndexError("El montículo está vacío")
        return self._eliminar_en(0)

    def eliminar(self, identificador):
        """Saca y devuelve el elemento con ese id, esté donde esté."""
        if identificador not in self._pos:
            raise KeyError(identificador)
        return self._eliminar_en(self._pos[identificador])

    def actualizar(self, elemento):
        """Reemplaza un elemento existente (mismo id) y lo reubica."""
        ident = self._id(elemento)
        if ident not in self._pos:
            raise KeyError(ident)
        i = self._pos[ident]
        self._datos[i] = elemento
        i = self._subir(i)
        self._bajar(i)

    # ------------------------------------------------------------------ #
    # Operaciones internas
    # ------------------------------------------------------------------ #
    def _eliminar_en(self, i):
        ultimo = len(self._datos) - 1
        self._intercambiar(i, ultimo)
        elemento = self._datos.pop()
        del self._pos[self._id(elemento)]
        if i < len(self._datos):
            # El elemento que se movió a la posición i puede tener que
            # subir o bajar; solo una de las dos hará algo.
            i = self._subir(i)
            self._bajar(i)
        return elemento

    def _menor(self, i, j):
        return self._clave(self._datos[i]) < self._clave(self._datos[j])

    def _intercambiar(self, i, j):
        self._datos[i], self._datos[j] = self._datos[j], self._datos[i]
        self._pos[self._id(self._datos[i])] = i
        self._pos[self._id(self._datos[j])] = j

    def _subir(self, i):
        """Sift-up: mueve el elemento hacia la raíz mientras sea menor que su padre."""
        while i > 0:
            padre = (i - 1) // 2
            if self._menor(i, padre):
                self._intercambiar(i, padre)
                i = padre
            else:
                break
        return i

    def _bajar(self, i):
        """Sift-down: mueve el elemento hacia las hojas mientras un hijo sea menor."""
        n = len(self._datos)
        while True:
            izq, der = 2 * i + 1, 2 * i + 2
            menor = i
            if izq < n and self._menor(izq, menor):
                menor = izq
            if der < n and self._menor(der, menor):
                menor = der
            if menor == i:
                return i
            self._intercambiar(i, menor)
            i = menor

    # ------------------------------------------------------------------ #
    # Verificación (para las pruebas)
    # ------------------------------------------------------------------ #
    def es_valido(self):
        """True si se cumple la propiedad de montículo y el mapa de posiciones es correcto."""
        for i in range(1, len(self._datos)):
            if self._menor(i, (i - 1) // 2):
                return False
        if len(self._pos) != len(self._datos):
            return False
        return all(self._pos[self._id(e)] == i for i, e in enumerate(self._datos))
