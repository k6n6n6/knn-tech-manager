from datetime import datetime
import json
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


def dashboard_resumen():
    datos = resumen()

    print("\n======DASHBOARD RESUMEN======\n")
    print(f"Clientes Registrados: {datos['clientes']}")
    print(f"Equipos Registrados: {datos['equipos']}")

    print("\n===ESTADO DE EQUIPOS===\n")
    for estado in ESTADOS:
        print(f"Equipos {estado}: {datos['por_estado'][estado]}")


#FUNCIONES PARA CLIENTES:

def limpiar_nombre(nombre):
    nombre = ' '.join(nombre.split())
    nombre = nombre.title()
    return nombre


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


def agregar_cliente():
    nombre = input("Nombre del cliente: ")
    telefono = input("Telefono: ")
    correo = input("Correo: ")
    try:
        cliente = crear_cliente(nombre, telefono, correo)
    except ValueError as error:
        print(f"Error al crear cliente: {error}")
        return
    
    print(f"Cliente {cliente['id']} - {cliente['nombre']} creado correctamente")


def mostrar_cliente(cliente):
    print(f"ID del cliente: {cliente['id']} - {cliente['nombre']}")
    print(f"Telefono: {cliente['telefono']}")
    print(f"Correo: {cliente['correo']}")
    print("-" * 30)


def listar_clientes():
    lista = obtener_clientes()

    if not lista:
        print("No hay clientes registrados")
        return

    print("\nLISTA DE CLIENTES:\n")
    for cliente in lista:
        mostrar_cliente(cliente)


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


def buscar_cliente():
    if not obtener_clientes():
        print("No hay clientes registrados")
        return

    dato = input("Ingrese ID, nombre, telefono o correo: ")

    try:
        resultados = buscar_clientes(dato)
    except ValueError as error:
        print(f"Error: {error}")
        return

    if not resultados:
        print("No se encontraron clientes")
        return

    print("\nRESULTADOS DE BUSQUEDA\n")
    for cliente in resultados:
        mostrar_cliente(cliente)


def obtener_nombre_cliente(id_cliente):
    for cliente in clientes:
        if cliente["id"] == id_cliente:
            return cliente["nombre"]

    return None


#FUNCIONES PARA EQUIPOS:

def limpiar_texto(texto):
    return " ".join(str(texto).split())


def limpiar_nombre(nombre):
    return limpiar_texto(nombre).title()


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


def agregar_equipo():
    if not obtener_clientes():
        print("Primero debes registrar un cliente")
        return

    try:
        id_cliente = int(input("ID del cliente: "))
    except ValueError:
        print("El ID debe ser un número")
        return

    nombre = input("Nombre del equipo: ")
    marca = input("Marca: ")
    modelo = input("Modelo: ")
    observacion = input("Observaciones: ")

    try:
        equipo = crear_equipo(id_cliente, nombre, marca, modelo, observacion)
    except ValueError as error:
        print(f"Error al crear equipo: {error}")
        return

    nombre_cliente = obtener_nombre_cliente(id_cliente)
    print(f"Equipo {equipo['id_equipo']} - {equipo['nombre']} agregado correctamente para: {nombre_cliente}")
   

def mostrar_equipo(equipo):
    nombre_cliente = obtener_nombre_cliente(equipo['id_cliente'])
    if nombre_cliente is None:
        nombre_cliente = "Desconocido"

    print(f"ID del cliente: {equipo['id_cliente']} - {nombre_cliente}")
    print(f"ID del equipo: {equipo['id_equipo']}")
    print(f"Nombre del equipo: {equipo['nombre']}")
    print(f"Marca: {equipo['marca']}")
    print(f"Modelo: {equipo['modelo']}")
    print(f"Fecha de ingreso: {equipo['fecha_ingreso']}")

    print("Bitácora:")
    for entrada in equipo.get("bitacora", []):
        print(f"  {entrada['fecha']} - {entrada['observacion']}")

    print(f"Estado: {equipo['estado']}")
    print("-" * 30)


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


def agregar_observacion():
    if not obtener_equipos():
        print("No hay equipos registrados")
        return

    try:
        id_equipo = int(input("ID del equipo: "))
    except ValueError:
        print("El ID debe ser un número")
        return

    observacion = input("Ingrese la observación: ")

    try:
        registrar_observacion(id_equipo, observacion)
    except ValueError as error:
        print(f"Error al registrar la observación: {error}")
        return

    print(f"Observación agregada al equipo {id_equipo} correctamente")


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


def cambiar_estado_equipo():
    if not obtener_equipos():
        print("No hay equipos registrados")
        return

    try:
        id_equipo = int(input("ID del equipo: "))
    except ValueError:
        print("El ID debe ser un número")
        return

    equipo = buscar_equipo_por_id(id_equipo)
    if equipo is None:
        print("No existe un equipo con ese ID")
        return

    print(f"Estado actual: {equipo['estado']}")
    print("Seleccione el nuevo estado:")
    for numero, estado in enumerate(ESTADOS, start=1):
        print(f"{numero}. {estado}")
    print("0. Cancelar")

    while True:
        try:
            opcion_estado = int(input("Opción: ").strip())
        except ValueError:
            print("Opción inválida")
            continue

        if opcion_estado == 0:
            print("Cambio de estado cancelado")
            return

        if not 1 <= opcion_estado <= len(ESTADOS):
            print("Opción inválida")
            continue

        break

    nuevo_estado = ESTADOS[opcion_estado - 1]

    try:
        cambiar_estado(id_equipo, nuevo_estado)
    except ValueError as error:
        print(f"Error al cambiar el estado: {error}")
        return

    print(f"Estado del equipo {id_equipo} actualizado a {nuevo_estado}")


def listar_equipos():
    lista = obtener_equipos()

    if not lista:
        print("No hay equipos registrados")
        return

    print("\nLISTA DE EQUIPOS\n")
    for equipo in lista:
        mostrar_equipo(equipo)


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


def buscar_equipo():
    if not obtener_equipos():
        print("No hay equipos registrados")
        return

    dato = input("Ingrese ID del equipo, nombre, marca, modelo, estado o cliente: ")

    try:
        resultados = buscar_equipos(dato)
    except ValueError as error:
        print(f"Error al buscar: {error}")
        return

    if not resultados:
        print("No se encontraron equipos")
        return

    print("\nRESULTADOS DE BUSQUEDA\n")
    for equipo in resultados:
        mostrar_equipo(equipo)


def obtener_bitacora(id_equipo):
    equipo = buscar_equipo_por_id(id_equipo)
    if equipo is None:
        raise ValueError(f"No existe un equipo con el ID {id_equipo}")

    return equipo.get("bitacora", [])


def ver_bitacora():
    if not obtener_equipos():
        print("No hay equipos registrados")
        return

    try:
        id_equipo = int(input("ID del equipo: "))
    except ValueError:
        print("El ID debe ser un número")
        return

    try:
        bitacora = obtener_bitacora(id_equipo)
    except ValueError as error:
        print(f"Error al ver la bitácora: {error}")
        return

    print(f"\n======Bitácora del equipo {id_equipo}======:\n")

    if not bitacora:
        print("Este equipo todavia no tiene observaciones.")
        return

    for entrada in bitacora:
        print(f"Fecha: {entrada['fecha']}")
        print(f"Observación: {entrada['observacion']}")
        print("-" * 30)


#MENU PRINCIPAL:

cargar_datos()

while True:
    print("\n====== knn. TECH MANAGER ======")
    print("1. Agregar cliente")
    print("2. Listar clientes")
    print("3. Buscar cliente")
    print("4. Agregar equipo")
    print("5. Listar equipos")
    print("6. Buscar equipo")
    print("7. Ver bitácora")
    print("8. Agregar observación a un equipo")
    print("9. Cambiar estado de un equipo")
    print("10. Ver Resumen")
    print("11. Salir")

    opcion = input("Seleccione una opcion: ")

    if opcion == "1":
        agregar_cliente()
    elif opcion == "2":
        listar_clientes()
    elif opcion == "3":
        buscar_cliente()
    elif opcion == "4":
        agregar_equipo()
    elif opcion == "5":
        listar_equipos()
    elif opcion == "6":
        buscar_equipo()
    elif opcion == "7":
        ver_bitacora()
    elif opcion == "8":
        agregar_observacion()
    elif opcion == "9":
        cambiar_estado_equipo()
    elif opcion == "10":
        dashboard_resumen()
    elif opcion == "11":
        print("Hasta luego")
        break
    else:
        print("Opcion invalida, intente de nuevo")

