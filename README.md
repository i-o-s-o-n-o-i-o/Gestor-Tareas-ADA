# Gestor de Tareas con Montículos y Árboles AVL

Proyecto de **Análisis y Diseño de Algoritmos (ADA)**: sistema de gestión de tareas que usa

- un **montículo binario** (heap) como cola de prioridad, para obtener siempre la tarea más urgente, y
- un **árbol AVL** como índice por identificador, para buscar cualquier tarea en O(log n).

Ambas estructuras están implementadas **desde cero** en Python (sin `heapq` ni librerías de árboles).

**Integrantes:**
- Geraldin Guerrero - 2436674-2724
- Elbert Leandro 
- Jesus Giovanny Mora
- Maria Jose Agudo Angulo

---

## Tecnologías

| Capa | Tecnología |
|---|---|
| Estructuras de datos | Python 3.10+ (implementación propia) |
| API REST | FastAPI + Uvicorn |
| Validación de datos | Pydantic |
| Interfaz gráfica (GUI) | HTML, CSS y JavaScript (sin frameworks) |
| Pruebas | pytest |

---

## Cómo poner a funcionar el programa

### 1. Requisitos previos
- **Python 3.10 o superior** → verificar con `python --version` (o `python3 --version`)
- **Git**

### 2. Clonar el repositorio
```bash
git clone https://github.com/USUARIO/proyecto-ada.git
cd proyecto-ada
```

### 3. Crear y activar un entorno virtual (recomendado)
**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```
**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 4. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 5. Ejecutar el servidor
Desde la carpeta raíz del proyecto:
```bash
uvicorn backend.app:app --reload
```

### 6. Abrir la aplicación
- **Interfaz gráfica:** http://localhost:8000
- **Documentación interactiva de la API:** http://localhost:8000/docs

Pulsa **"Cargar ejemplo"** para cargar tareas de prueba (incluye las del enunciado).

### 7. Ejecutar las pruebas
```bash
pytest -v
```
Con `pytest -v -s` también se imprimen las mediciones (alturas del AVL y tiempos de búsqueda).

---

## Funcionalidades

| Operación | Estructura usada | Complejidad |
|---|---|---|
| Agregar tarea | Heap + AVL | O(log n) |
| Ver tarea más prioritaria | Heap (raíz) | O(1) |
| Completar tarea más prioritaria | Heap (extraer) + AVL (eliminar) | O(log n) |
| Buscar tarea por ID | AVL | O(log n) |
| Completar tarea por ID | Heap (eliminar) + AVL (eliminar) | O(log n) |
| Editar tarea | AVL (actualizar) + Heap (reubicar) | O(log n) |
| Listar por ID | AVL (recorrido inorden) | O(n) |

La interfaz también **dibuja el árbol AVL** (con el factor de balance de cada nodo) y **el montículo** (como arreglo y como árbol), y muestra si ambas estructuras cumplen sus propiedades.

### Criterio de prioridad
1. Prioridad **alta > media > baja**
2. En caso de empate, la que **vence antes**
3. Si siguen empatadas, la que **se agregó primero**

### Decisiones de diseño
- **Min-heap con clave compuesta** `(-prioridad, fecha, orden de llegada)`: la tarea más urgente es la de clave menor.
- **Mapa de posiciones `id → índice`** dentro del heap: permite completar una tarea que *no* está en la raíz en O(log n), en lugar de buscarla en O(n).
- **Datos en memoria:** las propias estructuras son el almacenamiento (no se usa base de datos).

---

## Casos de prueba

| Prueba pedida | Archivo | Qué verifica |
|---|---|---|
| **Inserción** | `tests/test_heap.py` | Se insertan tareas con distintas prioridades y se comprueba que salen en orden |
| **Eliminación** | `tests/test_heap.py` | Tras cada extracción (y eliminación arbitraria) se valida la propiedad del montículo |
| **Indexación** | `tests/test_avl.py` | 10.000 búsquedas aleatorias en 50.000 elementos; ninguna visita más nodos que la altura (~log n) y se mide el tiempo |
| **Equilibrio** | `tests/test_avl.py` | Se insertan secuencias ordenadas (1, 2, 3, …) y se verifica que la altura queda en O(log n); se prueban los 4 casos de rotación (LL, RR, LR, RL) |
| Integración | `tests/test_gestor.py` | Ejemplo del enunciado, desempates, edición y la API completa |

---

## Estructura del proyecto

```
proyecto-ada/
├── backend/
│   ├── estructuras/
│   │   ├── heap.py        # Montículo binario
│   │   └── avl.py         # Árbol AVL
│   ├── modelos.py         # Modelo Tarea (Pydantic)
│   ├── gestor.py          # Coordina heap + AVL
│   └── app.py             # API FastAPI y servidor del frontend
├── frontend/
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── tests/
│   ├── test_heap.py
│   ├── test_avl.py
│   └── test_gestor.py
├── requirements.txt
├── pytest.ini
└── README.md
```

## Endpoints de la API

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/api/tareas?orden=prioridad\|id` | Listar tareas |
| POST | `/api/tareas` | Agregar tarea |
| GET | `/api/tareas/{id}` | Buscar por ID (AVL) |
| PATCH | `/api/tareas/{id}` | Editar tarea |
| DELETE | `/api/tareas/{id}` | Completar tarea por ID |
| GET | `/api/tareas/prioritaria` | Ver la tarea más prioritaria |
| POST | `/api/tareas/prioritaria/completar` | Completar la tarea más prioritaria |
| GET | `/api/estructuras` | Estado interno del AVL y del heap |
| POST | `/api/demo` | Cargar tareas de ejemplo |
| POST | `/api/reiniciar` | Borrar todas las tareas |

---

## Solución de problemas

- **`uvicorn: command not found`** → activa el entorno virtual o usa `python -m uvicorn backend.app:app --reload`.
- **`ModuleNotFoundError: No module named 'backend'`** → ejecuta el comando desde la carpeta raíz `proyecto-ada/`, no desde `backend/`.
- **El puerto 8000 está ocupado** → `uvicorn backend.app:app --reload --port 8001` y abre http://localhost:8001.
- **PowerShell no deja activar el entorno** → ejecuta una vez `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.
