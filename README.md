# knn.TECH-MANAGER

Sistema de gestión para taller de reparación de equipos, escrito en **Python** sobre **SQLite** y operado desde una interfaz de consola.

Permite registrar clientes y sus equipos, seguir el ciclo de reparación a través de seis estados, y mantener una bitácora cronológica de cada equipo con todas las observaciones técnicas.

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?logo=sqlite&logoColor=white)
![Tests](https://img.shields.io/badge/tests-37%20passing-brightgreen)
![Coverage](https://img.shields.io/badge/coverage-95%25-brightgreen)

---

## Demo

```
====== knn. TECH MANAGER ======
1. Agregar cliente
2. Listar clientes
3. Buscar cliente
4. Agregar equipo
5. Listar equipos
6. Buscar equipo
7. Ver bitácora
8. Agregar observación a un equipo
9. Cambiar estado de un equipo
10. Ver Resumen
11. Salir
Seleccione una opcion: 10

======DASHBOARD RESUMEN======

Clientes Registrados: 2
Equipos Registrados: 1

===ESTADO DE EQUIPOS===

Equipos Ingresado: 0
Equipos Evaluado: 0
Equipos Espera: 0
Equipos Reparando: 0
Equipos Finalizado: 1
Equipos Entregado: 0
```

---

## Funcionalidades

- **Clientes** — alta con validación y normalización de teléfono y correo, listado, búsqueda parcial y consulta por ID.
- **Equipos** — alta asociada a un cliente, con marca, modelo y observación inicial.
- **Ciclo de vida** — `Ingresado → Evaluado → Espera → Reparando → Finalizado → Entregado`, con transición controlada y registro automático del cambio.
- **Bitácora** — historial inmutable por equipo: observaciones manuales y cambios de estado, cada uno con su fecha.
- **Búsqueda** — insensible a mayúsculas y a tildes. Buscar `munoz` encuentra `Muñoz`; `perez` encuentra `Pérez`.
- **Dashboard** — totales y desglose de equipos por estado, incluyendo los estados sin equipos.

---

## Stack

| Pieza | Detalle |
|---|---|
| Lenguaje | Python 3.13 (solo biblioteca estándar + `phonenumbers`) |
| Persistencia | SQLite vía `sqlite3`, con claves foráneas activas |
| Interfaz | Consola interactiva por menú |
| Tests | `pytest` + `pytest-cov` |

La única dependencia externa es [`phonenumbers`](https://pypi.org/project/phonenumbers/), usada para validar y normalizar teléfonos chilenos a formato E.164 (`+56966123456`).

---

## Instalación

```bash
git clone https://github.com/k6n6n6/knn-tech-manager.git
cd knn-tech-manager

python -m venv .venv
source .venv/bin/activate        # Linux / macOS
.venv\Scripts\activate           # Windows

pip install -r requirements.txt
```

## Uso

```bash
python knn-manager.py
```

La base de datos (`knnDB.db`) se crea automáticamente junto al código en la primera ejecución, con su esquema completo. No hay pasos de instalación de base ni migraciones manuales.

> La base está excluida del repositorio vía `.gitignore`: los datos de clientes nunca se versionan.

---

## Arquitectura

```
knn-tech-manager/
├── knn-manager.py    # interfaz: menú, entradas y salida por pantalla
├── logica.py         # reglas de negocio y consultas SQL
├── db.py             # conexión, PRAGMA y creación del esquema
├── texto.py          # normalización de texto para búsquedas
├── verificar_db.py   # chequeo manual del esquema y de las restricciones
├── test_logica.py    # 37 tests automatizados
├── requirements.txt
└── .gitignore
```

La separación es deliberada: `knn-manager.py` **no contiene SQL ni reglas de negocio**, y `logica.py` **no imprime nada**. Esto permitió migrar la persistencia completa de archivos JSON a SQLite sin modificar una sola línea de la interfaz.

### Modelo de datos

```mermaid
erDiagram
    CLIENTES ||--o{ EQUIPOS : "posee"
    EQUIPOS  ||--o{ BITACORA : "registra"

    CLIENTES {
        integer id PK
        text    nombre
        text    telefono UK
        text    correo UK
    }
    EQUIPOS {
        integer id PK
        integer id_cliente FK
        text    nombre
        text    marca
        text    modelo
        text    fecha_ingreso
        text    estado
    }
    BITACORA {
        integer id PK
        integer id_equipo FK
        text    fecha
        text    observacion
    }
```

- `AUTOINCREMENT` en todas las tablas: un ID borrado nunca se reutiliza.
- `UNIQUE` en `telefono` y `correo`. Los datos ausentes se guardan como `NULL`, no como cadena vacía, para que `UNIQUE` no bloquee a los clientes sin teléfono.
- `PRAGMA foreign_keys = ON` en cada conexión: SQLite no valida claves foráneas por defecto.

---

## Decisiones de diseño

**Capa de traducción entre la base y la interfaz.**
La base usa `id`, `NULL` y fechas ISO 8601. La interfaz espera `id_equipo`, cadenas vacías y formato `dd/mm/YYYY-HH:MM`. Toda esa conversión vive en `logica.py`, en funciones dedicadas (`cliente_a_dict`, `equipo_a_dict`, `fecha_para_mostrar`). Ninguna capa conoce los detalles de la otra.

**Transacciones en operaciones compuestas.**
Cambiar el estado de un equipo son dos escrituras: un `UPDATE` sobre `equipos` y un `INSERT` en `bitacora`. Ambas van dentro de la misma transacción con un único `commit`. Si la segunda falla, la primera se revierte: no puede existir un cambio de estado sin su registro en la bitácora.

**Búsqueda insensible a mayúsculas y tildes.**
El `lower()` de SQLite solo funciona con ASCII, por lo que ni siquiera convierte la `Ñ` mayúscula. La solución descompone el texto con `unicodedata.normalize("NFD", ...)`, descarta las marcas diacríticas y aplica `casefold()`. Esa función de Python se expone a SQL mediante `conn.create_function("sin_acentos", 1, sin_acentos)`, registrada en `db.conectar()` para que toda conexión la tenga disponible.

**Normalizar para comparar, nunca para almacenar.**
La base guarda `Muñoz` con su `Ñ` y su mayúscula; solo la *comparación* usa la versión normalizada. Si se normalizara al guardar, la información se perdería de forma irreversible.

**Teléfonos en E.164.**
`phonenumbers` valida el número contra el país y lo normaliza a `+56966123456`. Así `56966123456`, `+56 9 6612 3456` y `9 6612 3456` se reconocen como el mismo cliente, y la restricción `UNIQUE` realmente evita duplicados.

---

## Tests

```bash
pip install pytest pytest-cov

python -m pytest -q
python -m pytest --cov=logica --cov=db --cov-report=term-missing
```

```
.....................................                                    [100%]
37 passed in 1.83s

Name        Stmts   Miss  Cover   Missing
-----------------------------------------
db.py          25      2    92%   66-67
logica.py     214     11    95%   14, 26, 29-30, 149, 199-201, 310-312
TOTAL         239     13    95%
```

Cada test corre contra una base SQLite temporal (`tmp_path`) inyectada con `monkeypatch`: nunca tocan `knnDB.db` ni dejan estado entre ejecuciones.

El 5 % sin cubrir es deliberado, no deuda pendiente: el bloque `if __name__ == "__main__"`, la rama `except Exception` de rollback (requeriría forzar un fallo artificial de SQLite) y validaciones defensivas internas.

---

## Estado del proyecto

Proyecto personal en desarrollo activo, con la persistencia y la capa de negocio ya probadas y estabilizadas. La interfaz de consola es el paso actual; la intención es incorporar una interfaz gráfica antes de su uso en producción.

### Roadmap

- [ ] Editar y eliminar clientes y equipos
- [ ] Interfaz gráfica de escritorio
- [ ] Exportación de órdenes de trabajo a PDF
- [ ] Respaldos automáticos de la base
- [ ] Búsqueda con `FTS5` para volúmenes grandes de registros
- [ ] `requirements-dev.txt` y CI con GitHub Actions

---

## Autor

**knn.** — [github.com/k6n6n6](https://github.com/k6n6n6)
