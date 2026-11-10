import json
from datetime import datetime

import phonenumbers


#PERSISTENCIA:

def guardar_datos():
    with open("clientes.json", "w", encoding="utf-8") as archivo:
        json.dump(clientes, archivo, indent=4, ensure_ascii=False)

    with open("equipos.json", "w", encoding="utf-8") as archivo:
        json.dump(equipos, archivo, indent=4, ensure_ascii=False)


def cargar_datos():
    global clientes
    global equipos

    try:
        with open("clientes.json", "r", encoding="utf-8") as archivo:
            clientes = json.load(archivo)
    except FileNotFoundError:
        clientes = []

    try:
        with open("equipos.json", "r", encoding="utf-8") as archivo:
            equipos = json.load(archivo)
    except FileNotFoundError:
        equipos = []


#DATOS:

clientes = []
equipos = []
ESTADOS = ["Ingresado", "Evaluado", "Espera", "Reparando", "Finalizado", "Entregado"]
ESTADO_INICIAL = ESTADOS[0]
PAIS_POR_DEFECTO = "CL"


def obtener_clientes():
    return clientes


def obtener_equipos():
    return equipos


#LIMPIEZA:

def limpiar_texto(texto):
    return " ".join(str(texto).split())


def limpiar_nombre(nombre):
    return limpiar_texto(nombre).title()


#DASHBOARD:

def resumen():
    por_estado = {estado: 0 for estado in ESTADOS}

    for equipo in equipos:
        estado = equipo.get("estado", ESTADO_INICIAL)
        por_estado[estado] = por_estado.get(estado, 0) + 1

    return {
        "clientes": len(clientes),
        "equipos": len(equipos),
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
    for cliente in clientes:
        if cliente.get(campo) == valor:
            return cliente
    return None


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

    if clientes:
        id_cliente = max(cliente["id"] for cliente in clientes) + 1
    else:
        id_cliente = 1

    cliente = {
        "id": id_cliente,
        "nombre": nombre,
        "telefono": telefono,
        "correo": correo
    }

    clientes.append(cliente)
    guardar_datos()
    return cliente


def buscar_clientes(texto):
    dato = limpiar_texto(texto).casefold()

    if not dato:
        raise ValueError("Debe ingresar un dato para buscar")

    return [
        cliente
        for cliente in clientes
        if any(
            dato in str(cliente.get(campo, "")).casefold()
            for campo in ("id", "nombre", "telefono", "correo")
        )
    ]


def obtener_nombre_cliente(id_cliente):
    for cliente in clientes:
        if cliente["id"] == id_cliente:
            return cliente["nombre"]

    return None


#FUNCIONES PARA EQUIPOS:

def crear_equipo(id_cliente, nombre, marca, modelo, observacion=""):
    nombre = limpiar_texto(nombre)
    marca = limpiar_texto(marca)
    modelo = limpiar_texto(modelo)
    observacion = limpiar_texto(observacion)

    if not nombre:
        raise ValueError("El nombre del equipo no puede estar vacío")

    if buscar_cliente_por_campo("id", id_cliente) is None:
        raise ValueError(f"El cliente con ID {id_cliente} no existe")

    id_equipo = max((equipo["id_equipo"] for equipo in equipos), default=0) + 1

    fecha_ingreso = datetime.now().strftime("%d/%m/%Y-%H:%M")
    equipo = {
        "id_cliente": id_cliente,
        "id_equipo": id_equipo,
        "nombre": nombre,
        "marca": marca,
        "modelo": modelo,
        "fecha_ingreso": fecha_ingreso,
        "bitacora": [],
        "estado": ESTADO_INICIAL
    }

    if observacion:
        agregar_a_bitacora(equipo, observacion, fecha_ingreso)

    equipos.append(equipo)
    guardar_datos()
    return equipo


def buscar_equipo_por_id(id_equipo):
    for equipo in equipos:
        if equipo["id_equipo"] == id_equipo:
            return equipo
    return None


def agregar_a_bitacora(equipo, texto, fecha=None):

    entrada = {
        "fecha": fecha or datetime.now().strftime("%d/%m/%Y-%H:%M"),
        "observacion": texto
    }
    equipo.setdefault("bitacora", []).append(entrada)
    return entrada


def registrar_observacion(id_equipo, observacion):
    observacion = limpiar_texto(observacion)

    if not observacion:
        raise ValueError("La observación no puede estar vacía")

    equipo = buscar_equipo_por_id(id_equipo)
    if equipo is None:
        raise ValueError(f"No existe un equipo con el ID {id_equipo}")

    agregar_a_bitacora(equipo, observacion)

    guardar_datos()
    return equipo


def cambiar_estado(id_equipo, nuevo_estado):
    if nuevo_estado not in ESTADOS:
        raise ValueError(f"Estado inválido: {nuevo_estado}")

    equipo = buscar_equipo_por_id(id_equipo)
    if equipo is None:
        raise ValueError(f"No existe un equipo con el ID {id_equipo}")

    estado_anterior = equipo["estado"]
    if nuevo_estado == estado_anterior:
        raise ValueError(f"El equipo ya se encuentra en estado {nuevo_estado}")

    equipo["estado"] = nuevo_estado
    agregar_a_bitacora(equipo, f"Estado cambiado de {estado_anterior} a {nuevo_estado}")

    guardar_datos()
    return equipo


def buscar_equipos(texto):
    dato = limpiar_texto(texto).casefold()

    if not dato:
        raise ValueError("Debe ingresar un dato para buscar")

    return [
        equipo
        for equipo in equipos
        if any(
            dato in str(equipo.get(campo, "")).casefold()
            for campo in ("id_equipo", "nombre", "marca", "modelo", "estado")
        )
        or dato in (obtener_nombre_cliente(equipo.get("id_cliente")) or "").casefold()
    ]


def obtener_bitacora(id_equipo):
    equipo = buscar_equipo_por_id(id_equipo)
    if equipo is None:
        raise ValueError(f"No existe un equipo con el ID {id_equipo}")

    return equipo.get("bitacora", [])
