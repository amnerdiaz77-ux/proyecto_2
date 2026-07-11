# API REST de Lista de Tareas (To-Do List)

API REST desarrollada con **FastAPI** para gestionar tareas. Usa **SQLite** a través del módulo estándar `sqlite3` (sin ORM), validación de entrada con **Pydantic** y está cubierta por tests con **pytest** + **httpx** (`TestClient`).

## Características

- 5 endpoints REST (listar con filtro por estado, detalle, crear, actualizar parcial, eliminar)
- Persistencia en SQLite mediante `sqlite3` estándar (sin ORM)
- Validación de datos con modelos Pydantic
- Manejo centralizado de errores vía `HTTPException` + handler global para errores no controlados
- 11 tests unitarios (pytest + TestClient)
- Servidor ASGI con Uvicorn

## Requisitos

- Python 3.12+
- pip

## Instalación

### 1. Crear el entorno virtual

```powershell
python -m venv .venv
```

### 2. Activar el entorno virtual

**Windows (PowerShell):**
```powershell
.\.venv\Scripts\Activate.ps1
```

**Windows (CMD):**
```cmd
.venv\Scripts\activate.bat
```

**Linux/Mac:**
```bash
source .venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

## Uso

### Iniciar el servidor de desarrollo

```bash
uvicorn src.main:app --reload
```

El servidor estará disponible en: **http://127.0.0.1:8000**

### Documentación interactiva

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

La base de datos SQLite se crea automáticamente como `todos.db` en la raíz del proyecto la primera vez que arranca la app (ver `src/database.py`).

## Endpoints disponibles

Los estados válidos de una tarea son `pending` y `done`.

### 1. Listar tareas

```http
GET /api/todos
GET /api/todos?status=pending
GET /api/todos?status=done
```

**Respuesta `200`:**
```json
[
  {
    "id": 1,
    "title": "Comprar leche",
    "description": "2 litros",
    "status": "pending",
    "created_at": "2026-07-11 20:20:35",
    "updated_at": "2026-07-11 20:20:35"
  }
]
```

### 2. Obtener una tarea

```http
GET /api/todos/{id}
```

- `200` con la tarea si existe.
- `404` si no existe.

### 3. Crear una tarea

```http
POST /api/todos
```

**Body:**
```json
{
  "title": "Mi nueva tarea",
  "description": "Detalle opcional"
}
```

`description` es opcional. `title` es obligatorio (1-200 caracteres).

**Respuesta `201`:** la tarea creada, con `status` inicial `"pending"`.

### 4. Actualizar una tarea (parcial)

```http
PATCH /api/todos/{id}
```

**Body (todos los campos son opcionales, pero se requiere al menos uno):**
```json
{
  "title": "Tarea actualizada",
  "description": "Nueva descripción",
  "status": "done"
}
```

- `200` con la tarea actualizada.
- `400` si no se envía ningún campo.
- `404` si la tarea no existe.

### 5. Eliminar una tarea

```http
DELETE /api/todos/{id}
```

- `204` sin contenido si se elimina correctamente.
- `404` si no existe.

## Testing

Ejecutar todos los tests:
```bash
pytest
```

Ejecutar con salida detallada:
```bash
pytest -v
```

**Resultado esperado:** 11/11 tests pasando (`tests/test_todos.py`). Cada test usa una base de datos SQLite temporal aislada (fixture con `tmp_path` + `monkeypatch` sobre `database.DB_PATH`), por lo que no tocan `todos.db`.

## Estructura del proyecto

```
proyecto_2/
├── src/
│   ├── __init__.py
│   ├── database.py      # Conexión SQLite (sqlite3 estándar) e init de la tabla `todos`
│   ├── models.py        # Modelos Pydantic: TodoCreate, TodoUpdate, TodoOut
│   └── main.py           # App FastAPI: endpoints y manejo de errores
├── tests/
│   └── test_todos.py     # Tests con pytest + TestClient (httpx)
├── .venv/                # Entorno virtual (no versionar)
├── requirements.txt       # Dependencias del proyecto
├── pytest.ini             # Configuración de pytest (pythonpath = .)
└── README.md
```

## Archivos principales

### `src/database.py`
Expone `get_connection()` (abre una conexión SQLite con `row_factory = sqlite3.Row`) e `init_db()`, que crea la tabla `todos` si no existe (`id`, `title`, `description`, `status` con `CHECK IN ('pending', 'done')`, `created_at`, `updated_at`).

### `src/models.py`
- `TodoCreate` — datos de entrada al crear (`title`, `description` opcional).
- `TodoUpdate` — datos de entrada al actualizar, todos opcionales (`title`, `description`, `status`).
- `TodoOut` — forma de salida de una tarea.

### `src/main.py`
App FastAPI con `lifespan` que llama a `init_db()` al arrancar, los 5 endpoints descritos arriba, y un `exception_handler(Exception)` global que responde `500` ante cualquier error no controlado.

### `tests/test_todos.py`
Cubre creación (éxito y validación fallida), listado (vacío, todos, filtrado por estado), detalle (existente y 404), actualización (campos, 404, sin campos → 400) y borrado (existente y 404).

## Limpiar la base de datos

Para resetear la base de datos de desarrollo y empezar de cero, elimina el archivo `todos.db` en la raíz del proyecto:

```bash
rm todos.db
```

Se volverá a crear vacía la próxima vez que arranque la app.

## Troubleshooting

### Error: "No module named 'src'"
Asegúrate de:
1. Estar en la carpeta raíz del proyecto (`proyecto_2`).
2. Ejecutar `pytest`/`uvicorn` con el entorno virtual activado.
3. Que exista `pytest.ini` en la raíz (define `pythonpath = .` para que `tests/` pueda importar `src`).

### Error: "Address already in use"
El puerto 8000 ya está en uso. Usa otro puerto:
```bash
uvicorn src.main:app --reload --port 8001
```

### Los tests fallan
Verifica:
1. Que las dependencias estén instaladas: `pip install -r requirements.txt`.
2. Que ejecutas `pytest` desde la raíz del proyecto (donde está `pytest.ini`).
