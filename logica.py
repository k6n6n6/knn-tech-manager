import sqlite3
from datetime import datetime

import phonenumbers

import db


#PERSISTENCIA:

def cargar_datos():
    db.inicializar()



#FECHAS:


def ahora_iso():
    return datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


def fecha_para_mostrar(fecha_iso):
    if not fecha_iso:
        return ""
    try:
        return datetime.strptime(fecha_iso, "%Y-%m-%dT%H:%M:%S").strftime("%d/%m/%Y-%H:%M")
    except ValueError:
        return fecha_iso



#DATOS:


CAMPOS_CLIENTE = ("id", "nombre", "telefono", "correo")
ESTADOS = ["Ingresado", "Evaluado", "Espera", "Reparando", "Finalizado", "Entregado"]
ESTADO_INICIAL = ESTADOS[0]
PAIS_POR_DEFECTO = "CL"


def obtener_clientes():
    conn = db.conectar()
    try:
        filas = conn.execute(
            "SELECT id, nombre, telefono, correo FROM clientes ORDER BY id"
        ).fetchall()
        return [cliente_a_dict(fila) for fila in filas]
    finally:
        conn.close()

#################################
def obtener_equipos():
    conn = db.conectar()
    try:
        filas = conn.execute(
            "SELECT * FROM equipos ORDER BY id"
        ).fetchall()
        return [equipo_a_dict(conn, fila) for fila in filas]
    finally:
        conn.close()


#LIMPIEZA:

def limpiar_texto(texto):
    return " ".join(str(texto).split())


def limpiar_nombre(nombre):
    return limpiar_texto(nombre).title()


def cliente_a_dict(fila):
    return {
        "id": fila["id"],
        "nombre": fila ["nombre"],
        "telefono": fila ["telefono"] or "",
        "correo": fila ["correo"] or "",
    }

















#DASHBOARD:

def resumen():
    conn = db.conectar()
    try:
        total_clientes = conn.execute("SELECT COUNT(*) FROM clientes").fetchone()[0]
        total_equipos = conn.execute("SELECT COUNT(*) FROM equipos").fetchone()[0]

        por_estado = {estado: 0 for estado in ESTADOS}

        for fila in conn.execute(
            "SELECT estado, COUNT(*) AS total FROM equipos GROUP BY estado"
        ):
            por_estado[fila["estado"]] = fila["total"]
    finally:
        conn.close()

    return {
        "clientes": total_clientes,
        "equipos": total_equipos,
        "por_estado": por_estado,
    }
































#FUNCIONES PARA CLIENTES:

def normalizar_telefono(telefono):
    try:
        numero_parseado = phonenumbers.parse(telefono, PAIS_POR_DEFECTO)

    except phonenumbers.NumberParseException:
        raise ValueError("El formato del texto no corresponde a un teléfono")

    if not phonenumbers.is_valid_number(numero_parseado):
        raise ValueError("Número de teléfono inválido para el país indicado")

    return phonenumbers.format_number(numero_parseado, phonenumbers.PhoneNumberFormat.E164)


def normalizar_correo(texto):
    correo_limpio = texto.strip().lower()

    if " " in correo_limpio:
        raise ValueError("El correo electrónico no puede contener espacios internos.")

    partes = correo_limpio.split("@")
    if len(partes) != 2:
        raise ValueError("El correo debe contener exactamente un símbolo '@'.")

    usuario, dominio = partes
    if not usuario or not dominio:
        raise ValueError("El correo no puede tener vacía la parte del usuario o del dominio.")

    if "." not in dominio:
        raise ValueError("El dominio del correo (después del '@') debe contener un punto.")
    if dominio.endswith("."):
        raise ValueError("El dominio del correo no puede terminar en punto.")

    return correo_limpio


def buscar_cliente_por_campo(campo, valor):
    if campo not in CAMPOS_CLIENTE:
        raise ValueError(f"Campo no permitido: {campo}")

    conn = db.conectar()
    try:
        fila = conn.execute(
            f"SELECT id, nombre, telefono, correo FROM clientes WHERE {campo} = ?",
            (valor,),
        ).fetchone()
    finally:
        conn.close()

    if fila is None:
        return None
    return cliente_a_dict(fila)






    


def crear_cliente(nombre, telefono, correo):
    nombre = limpiar_nombre(nombre)
    if not nombre:
        raise ValueError("El nombre del cliente no puede estar vacío")

    telefono = telefono.strip()
    if telefono:
        telefono = normalizar_telefono(telefono)

    correo = correo.strip()
    if correo:
        correo = normalizar_correo(correo)

    if not telefono and not correo:
        raise ValueError("Debes indicar al menos un teléfono o un correo electrónico para el cliente")

    if telefono:
        existente = buscar_cliente_por_campo("telefono", telefono)
        if existente is not None:
            raise ValueError(f"El teléfono ya está registrado por el cliente ID {existente['id']}.")

    if correo:
        existente = buscar_cliente_por_campo("correo", correo)
        if existente is not None:
            raise ValueError(f"El correo electrónico ya está registrado por el cliente ID {existente['id']}.")

    conn = db.conectar()
    try:
        cursor = conn.execute(
            "INSERT INTO clientes(nombre, telefono, correo) VALUES (?, ?, ?)",
            (nombre, telefono or None, correo or None),
        )
        conn.commit()
        id_cliente = cursor.lastrowid
    except sqlite3.IntegrityError:
        conn.rollback()
        raise ValueError("Ese telefono o correo ya esta registrado por otro cliente")
    finally:
        conn.close()

    return {
        "id": id_cliente,
        "nombre": nombre,
        "telefono": telefono or "",
        "correo": correo or "",
    }
    












def buscar_clientes(texto):
    dato = limpiar_texto(texto).casefold()

    if not dato:
        raise ValueError("Debe ingresar un dato para buscar")

    patron = f"%{dato}%"

    conn = db.conectar()
    try:
        filas = conn.execute(
            """SELECT id, nombre, telefono, correo FROM clientes
            WHERE CAST(id AS TEXT) LIKE ?
                OR lower(nombre) LIKE ?
                OR lower(telefono) LIKE ?
                OR lower(correo) LIKE ?
            ORDER BY id""",
            (patron, patron, patron, patron),
        ).fetchall()
    finally:
        conn.close()

    return [cliente_a_dict(fila) for fila in filas]













def obtener_nombre_cliente(id_cliente):
    conn = db.conectar()
    try:
        fila = conn.execute(
            "SELECT nombre FROM clientes WHERE id = ?", (id_cliente,)
        ).fetchone()
    finally:
        conn.close()

    if fila is None:
        return None
    return fila["nombre"]



















#FUNCIONES PARA EQUIPOS:


def leer_bitacora(conn, id_equipo):
    filas = conn.execute(
        "SELECT fecha, observacion FROM bitacora WHERE id_equipo = ? ORDER BY id",
        (id_equipo,),
    ).fetchall()

    return [
        {"fecha": fecha_para_mostrar(fila["fecha"]), "observacion": fila["observacion"]}
        for fila in filas
    ]


def equipo_a_dict(conn, fila):
    return {
        "id_cliente": fila["id_cliente"],
        "id_equipo": fila["id"],
        "nombre": fila["nombre"],
        "marca": fila["marca"] or "",
        "modelo": fila["modelo"] or "",
        "fecha_ingreso": fecha_para_mostrar(fila["fecha_ingreso"]),
        "estado": fila["estado"],
        "bitacora": leer_bitacora(conn, fila["id"]),
    }















def crear_equipo(id_cliente, nombre, marca, modelo, observacion=""):
    nombre = limpiar_texto(nombre)
    marca = limpiar_texto(marca)
    modelo = limpiar_texto(modelo)
    observacion = limpiar_texto(observacion)

    if not nombre:
        raise ValueError("El nombre del equipo no puede estar vacío")

    if buscar_cliente_por_campo("id", id_cliente) is None:
        raise ValueError(f"El cliente con ID {id_cliente} no existe")

    fecha_ingreso = ahora_iso()

    conn = db.conectar()
    try:
        cursor = conn.execute(
            """INSERT INTO equipos(id_cliente, nombre, marca, modelo, fecha_ingreso, estado)
            VALUES (?, ?, ?, ?, ?, ?)""",
            (id_cliente, nombre, marca or None, modelo or None, fecha_ingreso, ESTADO_INICIAL),
        )
        id_equipo = cursor.lastrowid

        if observacion:
            conn.execute(
                "INSERT INTO bitacora(id_equipo, fecha, observacion) VALUES (?, ?, ?)",
                (id_equipo, fecha_ingreso, observacion),
            )

        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    return buscar_equipo_por_id(id_equipo)         


    





























def buscar_equipo_por_id(id_equipo):
    conn = db.conectar()
    try:
        fila = conn.execute(
            "SELECT * FROM equipos WHERE id = ?", (id_equipo,)
        ).fetchone()

        if fila is None:
            return None
        return equipo_a_dict(conn, fila)
    finally:
        conn.close()









































def registrar_observacion(id_equipo, observacion):
    observacion = limpiar_texto(observacion)

    if not observacion:
        raise ValueError("La observación no puede estar vacía")

    conn = db.conectar()
    try:
        existe = conn.execute(
            "SELECT 1 FROM equipos WHERE id = ?", (id_equipo,)
        ).fetchone()

        if existe is None:
            raise ValueError(f"No existe un equipo con el ID {id_equipo}")

        conn.execute(
            "INSERT INTO bitacora(id_equipo, fecha, observacion) VALUES (?, ?, ?)",
            (id_equipo, ahora_iso(), observacion),
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    return buscar_equipo_por_id(id_equipo)

















def cambiar_estado(id_equipo, nuevo_estado):
    if nuevo_estado not in ESTADOS:
        raise ValueError(f"Estado inválido: {nuevo_estado}")

    conn = db.conectar()
    try:
        fila = conn.execute(
            "SELECT estado FROM equipos WHERE id = ?" , (id_equipo,)
        ).fetchone()

        if fila is None:
            raise ValueError(f"No existe un equipo con el ID {id_equipo}")

        estado_anterior = fila["estado"]
        if nuevo_estado == estado_anterior:
            raise ValueError(f"El equipo ya se encuentra en estado {nuevo_estado}")

        conn.execute(
            "UPDATE equipos SET estado = ? WHERE id = ?",
            (nuevo_estado, id_equipo),
        )
        conn.execute(
            "INSERT INTO bitacora(id_equipo, fecha, observacion) VALUES (?, ?, ?)",
            (id_equipo, ahora_iso(), f"Estado cambiado de {estado_anterior} a {nuevo_estado}"),
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    return buscar_equipo_por_id(id_equipo)
























def buscar_equipos(texto):
    dato = limpiar_texto(texto).casefold()

    if not dato:
        raise ValueError("Debe ingresar un dato para buscar")

    patron = f"%{dato}%"

    conn = db.conectar()
    try:
        filas = conn.execute(
            """SELECT e.* FROM equipos e
            JOIN clientes c ON c.id = e.id_cliente
            WHERE CAST(e.id AS TEXT) LIKE ?
                OR lower(e.nombre) LIKE ?
                OR lower(e.marca) LIKE ?
                OR lower(e.modelo) LIKE ?
                OR lower(e.estado) LIKE ?
                OR lower(c.nombre) LIKE ?
            ORDER BY e.id""",
            (patron, patron, patron, patron, patron, patron),
        ).fetchall()
        return [equipo_a_dict(conn, fila) for fila in filas]
    finally:
        conn.close()























def obtener_bitacora(id_equipo):
    equipo = buscar_equipo_por_id(id_equipo)
    if equipo is None:
        raise ValueError(f"No existe un equipo con el ID {id_equipo}")

    return equipo.get("bitacora", [])
