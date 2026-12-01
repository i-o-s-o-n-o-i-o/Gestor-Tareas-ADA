"""
Árbol AVL implementado desde cero.

Es un árbol binario de búsqueda ordenado por una clave única (el id de la
tarea) que se mantiene equilibrado: en cada nodo, la diferencia de alturas
entre el subárbol izquierdo y el derecho (factor de balance) está en {-1, 0, 1}.
Si una inserción o eliminación rompe esa regla, se aplican rotaciones:

    Caso LL  -> rotación simple a la derecha
    Caso RR  -> rotación simple a la izquierda
    Caso LR  -> rotación izquierda en el hijo + rotación derecha
    Caso RL  -> rotación derecha en el hijo + rotación izquierda

Como la altura siempre es O(log n), las operaciones son O(log n):
    insertar, buscar, eliminar, actualizar   O(log n)
    inorden (listar ordenado)                 O(n)
"""


class NodoAVL:
    __slots__ = ("clave", "valor", "izq", "der", "altura")

    def __init__(self, clave, valor):
        self.clave = clave
        self.valor = valor
        self.izq = None
        self.der = None
        self.altura = 1


class ArbolAVL:
    def __init__(self):
        self.raiz = None
        self._tamano = 0
        self.rotaciones = 0  # contador para demostrar el reequilibrio

    # ------------------------------------------------------------------ #
    # Utilidades de altura y balance
    # ------------------------------------------------------------------ #
    @staticmethod
    def _altura(nodo):
        return nodo.altura if nodo else 0

    def _actualizar_altura(self, nodo):
        nodo.altura = 1 + max(self._altura(nodo.izq), self._altura(nodo.der))

    def _balance(self, nodo):
        return self._altura(nodo.izq) - self._altura(nodo.der) if nodo else 0

    # ------------------------------------------------------------------ #
    # Rotaciones
    # ------------------------------------------------------------------ #
    def _rotar_derecha(self, y):
        #       y            x
        #      / \          / \
        #     x   C  -->   A   y
        #    / \              / \
        #   A   B            B   C
        x = y.izq
        y.izq = x.der
        x.der = y
        self._actualizar_altura(y)
        self._actualizar_altura(x)
        self.rotaciones += 1
        return x

    def _rotar_izquierda(self, x):
        #     x                y
        #    / \              / \
        #   A   y    -->     x   C
        #      / \          / \
        #     B   C        A   B
        y = x.der
        x.der = y.izq
        y.izq = x
        self._actualizar_altura(x)
        self._actualizar_altura(y)
        self.rotaciones += 1
        return y

    def _rebalancear(self, nodo):
        self._actualizar_altura(nodo)
        balance = self._balance(nodo)

        if balance > 1:  # cargado a la izquierda
            if self._balance(nodo.izq) < 0:  # caso LR
                nodo.izq = self._rotar_izquierda(nodo.izq)
            return self._rotar_derecha(nodo)  # caso LL

        if balance < -1:  # cargado a la derecha
            if self._balance(nodo.der) > 0:  # caso RL
                nodo.der = self._rotar_derecha(nodo.der)
            return self._rotar_izquierda(nodo)  # caso RR

        return nodo

    # ------------------------------------------------------------------ #
    # Consultas
    # ------------------------------------------------------------------ #
    def __len__(self):
        return self._tamano

    def __contains__(self, clave):
        return self._buscar_nodo(clave) is not None

    def altura(self):
        return self._altura(self.raiz)

    def _buscar_nodo(self, clave):
        nodo = self.raiz
        while nodo:
            if clave == nodo.clave:
                return nodo
            nodo = nodo.izq if clave < nodo.clave else nodo.der
        return None

    def buscar(self, clave):
        """Devuelve el valor asociado a la clave, o None si no existe."""
        nodo = self._buscar_nodo(clave)
        return nodo.valor if nodo else None

    def buscar_con_pasos(self, clave):
        """Igual que buscar, pero también devuelve cuántos nodos se visitaron."""
        nodo, pasos = self.raiz, 0
        while nodo:
            pasos += 1
            if clave == nodo.clave:
                return nodo.valor, pasos
            nodo = nodo.izq if clave < nodo.clave else nodo.der
        return None, pasos

    def inorden(self):
        """Lista de valores ordenados por clave (recorrido iterativo)."""
        resultado, pila, nodo = [], [], self.raiz
        while pila or nodo:
            while nodo:
                pila.append(nodo)
                nodo = nodo.izq
            nodo = pila.pop()
            resultado.append(nodo.valor)
            nodo = nodo.der
        return resultado

    # ------------------------------------------------------------------ #
    # Inserción
    # ------------------------------------------------------------------ #
    def insertar(self, clave, valor):
        self.raiz = self._insertar(self.raiz, clave, valor)
        self._tamano += 1

    def _insertar(self, nodo, clave, valor):
        if nodo is None:
            return NodoAVL(clave, valor)
        if clave < nodo.clave:
            nodo.izq = self._insertar(nodo.izq, clave, valor)
        elif clave > nodo.clave:
            nodo.der = self._insertar(nodo.der, clave, valor)
        else:
            raise KeyError(f"La clave {clave} ya existe en el árbol")
        return self._rebalancear(nodo)

    # ------------------------------------------------------------------ #
    # Actualización (misma clave, nuevo valor; no cambia la forma del árbol)
    # ------------------------------------------------------------------ #
    def actualizar(self, clave, valor):
        nodo = self._buscar_nodo(clave)
        if nodo is None:
            raise KeyError(clave)
        nodo.valor = valor

    # ------------------------------------------------------------------ #
    # Eliminación
    # ------------------------------------------------------------------ #
    def eliminar(self, clave):
        """Elimina la clave y devuelve su valor."""
        nodo = self._buscar_nodo(clave)
        if nodo is None:
            raise KeyError(clave)
        valor = nodo.valor
        self.raiz = self._eliminar(self.raiz, clave)
        self._tamano -= 1
        return valor

    def _eliminar(self, nodo, clave):
        if nodo is None:
            return None
        if clave < nodo.clave:
            nodo.izq = self._eliminar(nodo.izq, clave)
        elif clave > nodo.clave:
            nodo.der = self._eliminar(nodo.der, clave)
        else:
            # Caso 1 y 2: cero o un hijo -> se reemplaza por el hijo
            if nodo.izq is None:
                return nodo.der
            if nodo.der is None:
                return nodo.izq
            # Caso 3: dos hijos -> se copia el sucesor (mínimo del subárbol
            # derecho) y luego se elimina ese sucesor
            sucesor = nodo.der
            while sucesor.izq:
                sucesor = sucesor.izq
            nodo.clave, nodo.valor = sucesor.clave, sucesor.valor
            nodo.der = self._eliminar(nodo.der, sucesor.clave)
        return self._rebalancear(nodo)

    # ------------------------------------------------------------------ #
    # Visualización y verificación
    # ------------------------------------------------------------------ #
    def a_dict(self, valor_a_dict=None):
        """Árbol como diccionarios anidados (para enviarlo al frontend en JSON)."""

        def convertir(nodo):
            if nodo is None:
                return None
            return {
                "clave": nodo.clave,
                "altura": nodo.altura,
                "balance": self._balance(nodo),
                "valor": valor_a_dict(nodo.valor) if valor_a_dict else None,
                "izq": convertir(nodo.izq),
                "der": convertir(nodo.der),
            }

        return convertir(self.raiz)

    def es_avl(self):
        """True si el árbol cumple orden de BST, alturas correctas y balance en [-1, 1]."""

        def revisar(nodo, minimo, maximo):
            # devuelve la altura real o -1 si algo falla
            if nodo is None:
                return 0
            if (minimo is not None and nodo.clave <= minimo) or (
                maximo is not None and nodo.clave >= maximo
            ):
                return -1
            hi = revisar(nodo.izq, minimo, nodo.clave)
            hd = revisar(nodo.der, nodo.clave, maximo)
            if hi < 0 or hd < 0 or abs(hi - hd) > 1:
                return -1
            altura = 1 + max(hi, hd)
            return altura if altura == nodo.altura else -1

        return revisar(self.raiz, None, None) >= 0
