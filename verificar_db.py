"""Verificacion rapida del estado de la base de datos.

Uso:
    python verificar_db.py

No deja datos: todas las pruebas se deshacen con rollback.
"""

import sqlite3 as sql

import db


def main():
    db.inicializar()
    conn = db.conectar()

    try:
        print("=" * 50)
        print("ESTADO DE LA BASE")
        print("=" * 50)

        # Si esto sale APAGADAS, alguna conexion no ejecuto el PRAGMA.
        fk = conn.execute("PRAGMA foreign_keys").fetchone()[0]
        print(f"Claves foraneas : {'ACTIVADAS' if fk else 'APAGADAS  <-- REVISAR conectar()'}")

        tablas = [
            fila[0]
            for fila in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
            )
        ]
        print(f"Tablas          : {', '.join(tablas)}")

        print("\n" + "=" * 50)
        print("REGISTROS")
        print("=" * 50)
        for tabla in ("clientes", "equipos", "bitacora"):
            cantidad = conn.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0]
            print(f"{tabla:10} : {cantidad}")

        print("\n" + "=" * 50)
        print("PRUEBAS (se deshacen al final)")
        print("=" * 50)

        # 1. Clave foranea: equipo de un cliente que no existe
        try:
            conn.execute(
                "INSERT INTO equipos(id_cliente, nombre, fecha_ingreso) "
                "VALUES (999999, 'Fantasma', '2026-01-01T00:00:00')"
            )
            print("Clave foranea   : NO bloqueo  <-- REVISAR")
        except sql.IntegrityError:
            print("Clave foranea   : OK (bloqueo el equipo huerfano)")

        # 2. UNIQUE con NULL: dos clientes sin correo deben poder existir
        try:
            conn.execute("INSERT INTO clientes(nombre, telefono, correo) VALUES ('A', NULL, NULL)")
            conn.execute("INSERT INTO clientes(nombre, telefono, correo) VALUES ('B', NULL, NULL)")
            print("UNIQUE + NULL   : OK (dos clientes sin correo conviven)")
        except sql.IntegrityError as error:
            print(f"UNIQUE + NULL   : FALLA ({error})")

        # 3. UNIQUE real: dos clientes con el mismo telefono
        try:
            conn.execute("INSERT INTO clientes(nombre, telefono, correo) VALUES ('C', '56900000001', NULL)")
            conn.execute("INSERT INTO clientes(nombre, telefono, correo) VALUES ('D', '56900000001', NULL)")
            print("Telefono dupl.  : NO bloqueo  <-- REVISAR")
        except sql.IntegrityError:
            print("Telefono dupl.  : OK (bloqueo el duplicado)")

    finally:
        conn.rollback()
        conn.close()
        print("\nPruebas deshechas. La base quedo como estaba.")


if __name__ == "__main__":
    main()
