import sqlite3 as sql



NOMBRE_DB = "knnDB.db"


def conectar():
    conn = sql.connect(NOMBRE_DB)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sql.Row
    return conn



def crear_tablas(conn):
    cursor = conn.cursor()
    cursor.execute(
        """CREATE TABLE IF NOT EXISTS clientes(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            telefono TEXT UNIQUE,
            correo TEXT UNIQUE
        )"""
    )
    cursor.execute(
        """CREATE TABLE IF NOT EXISTS equipos(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_cliente INTEGER NOT NULL REFERENCES clientes(id),
            nombre TEXT NOT NULL,
            marca TEXT,
            modelo TEXT,
            fecha_ingreso TEXT NOT NULL,
            estado TEXT NOT NULL DEFAULT 'Ingresado'
            )"""
    )
    cursor.execute(
        """CREATE TABLE IF NOT EXISTS bitacora(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_equipo INTEGER NOT NULL REFERENCES equipos(id),
            fecha TEXT NOT NULL,
            observacion TEXT NOT NULL
            )"""
    )



def inicializar():
    conn = conectar()
    try:
        crear_tablas(conn)
        conn.commit()
    finally:
        conn.close()



if __name__ == "__main__":
    inicializar()
    print("Base de datos lista.")
    