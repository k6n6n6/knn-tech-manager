from datetime import datetime
import json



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


#DASHBOARD:

def dashboard_resumen():
    print("\n======DASHBOARD RESUMEN======\n")
    print(f"Clientes Registrados: {len(clientes)}")
    print(f"Equipos Registrados: {len(equipos)}")

    ingresados = 0
    evaluados = 0
    espera = 0
    reparando = 0
    finalizados = 0
    entregados = 0

    for equipo in equipos:
        estado = equipo.get("estado", "").casefold()
        if estado == "ingresado":
            ingresados += 1
        elif estado == "evaluado":
            evaluados += 1
        elif estado == "espera":
            espera += 1
        elif estado == "reparando":
            reparando += 1
        elif estado == "finalizado":
            finalizados += 1
        elif estado == "entregado":
            entregados += 1

    print("\n===ESTADO DE EQUIPOS===\n")
    print(f"Equipos Ingresados: {ingresados}")
    print(f"Equipos Evaluados: {evaluados}")
    print(f"Equipos en Espera: {espera}")
    print(f"Equipos en Reparación: {reparando}")
    print(f"Equipos Finalizados: {finalizados}")
    print(f"Equipos Entregados: {entregados}")




#FUNCIONES PARA CLIENTES:

def agregar_cliente():
    if clientes:
        id_cliente = max(cliente["id"] for cliente in clientes) + 1
    else:
        id_cliente = 1

    nombre = input("Nombre del cliente: ")
    telefono = input("Telefono: ")
    correo = input("Correo: ")

    cliente = {
        "id": id_cliente,
        "nombre": nombre,
        "telefono": telefono,
        "correo": correo
    }

    clientes.append(cliente)
    guardar_datos()
    print("Cliente agregado correctamente")


def listar_clientes():
    if  len(clientes) == 0:
        print("No hay clientes registrados")
        return

    print("\nLISTA DE CLIENTES:\n")

    for cliente in clientes:
        print(f"ID: {cliente['id']}")
        print(f"Nombre: {cliente['nombre']}")
        print(f"Telefono: {cliente['telefono']}")
        print(f"Correo: {cliente['correo']}")
        print("-" * 30)


def buscar_cliente():
    if len(clientes) == 0:
        print("No hay clientes registrados")
        return

    dato = input("Ingrese ID, nombre, telefono o correo: ").strip()
    if not dato:
        print("Debe ingresar un dato para buscar")
        return

    dato = dato.casefold()
    resultados = [
        cliente
        for cliente in clientes
        if any(
            dato in str(cliente[campo]).casefold()
            for campo in ("id", "nombre", "telefono", "correo")
        )
    ]

    if not resultados:
        print("No se encontraron clientes")
        return

    print("\nRESULTADOS DE BUSQUEDA\n")
    for cliente in resultados:
        print(f"ID: {cliente['id']}")
        print(f"Nombre: {cliente['nombre']}")
        print(f"Telefono: {cliente['telefono']}")
        print(f"Correo: {cliente['correo']}")
        print("-" * 30)


def obtener_nombre_cliente(id_cliente):
    for cliente in clientes:
        if cliente["id"] == id_cliente:
            return cliente["nombre"]

    return None


#FUNCIONES PARA EQUIPOS:

def agregar_equipo():
    if not clientes:
        print("Primero debes registrar un cliente")
        return

    try:
        id_cliente = int(input("ID del cliente: "))
    except ValueError:
        print("El ID debe ser un número")
        return

    nombre_cliente = obtener_nombre_cliente(id_cliente)
    if nombre_cliente is None:
        print("Cliente no existe")
        return

    if equipos:
        id_equipo = max(equipo["id_equipo"] for equipo in equipos) + 1
    else:
        id_equipo = 1

    nombre = input("Nombre del equipo: ")
    marca = input("Marca: ")
    modelo = input("Modelo: ")
    fecha_ingreso = datetime.now().strftime("%d/%m/%Y-%H:%M")
    observaciones_inicial = input("Observaciones: ").strip()

    bitacora = []
    if observaciones_inicial:
        bitacora.append({
            "fecha": fecha_ingreso,
            "observacion": observaciones_inicial
        })
    
    equipo = {
        "id_cliente": id_cliente,
        "id_equipo": id_equipo,
        "nombre": nombre,
        "marca": marca,
        "modelo": modelo,
        "fecha_ingreso": fecha_ingreso,
        "bitacora": bitacora,
        "estado": "Ingresado"
    }

    equipos.append(equipo)
    guardar_datos()
    print(f"Equipo agregado correctamente para: {nombre_cliente}")
   


def agregar_observacion():
    if not equipos:
        print("No hay equipos registrados")
        return

    try:
        id_equipo = int(input("ID del equipo: "))
    except ValueError:
        print("El ID debe ser un número")
        return

    equipo_encontrado = None

    for equipo in equipos:
        if equipo["id_equipo"] == id_equipo:
            equipo_encontrado = equipo
            break

    if equipo_encontrado is None:
        print("No existe un equipo con ese ID")
        return

    observacion = input("Ingrese la observación: ").strip()
    if not observacion:
        print("Debe ingresar una observación")
        return
    
    fecha_observacion = datetime.now().strftime("%d/%m/%Y-%H:%M")
    equipo_encontrado.setdefault("bitacora", []).append({
        "fecha": fecha_observacion,
        "observacion": observacion
    })

    guardar_datos()
    print(f"Observación agregada al equipo {id_equipo} correctamente")


def cambiar_estado_equipo():
    if not equipos:
        print("No hay equipos registrados")
        return

    try:
        id_equipo = int(input("ID del equipo: "))
    except ValueError:
        print("El ID debe ser un número")
        return

    equipo_encontrado = None

    for equipo in equipos:
        if equipo["id_equipo"] == id_equipo:
            equipo_encontrado = equipo
            break

    if equipo_encontrado is None:
        print("No existe un equipo con ese ID")
        return

    estados = {
        "1": "Evaluado",
        "2": "Espera",
        "3": "Reparando",
        "4": "Finalizado",
        "5": "Entregado"
    }

    print("Selecciona el nuevo estado:")
    print("1. Evaluado")
    print("2. Espera")
    print("3. Reparando")
    print("4. Finalizado")
    print("5. Entregado")

    opcion_estado = input("Opción: ").strip()

    if opcion_estado not in estados:
        print("Opción inválida")
        return

    estado_anterior = equipo_encontrado["estado"]
    nuevo_estado = estados[opcion_estado]

    if nuevo_estado == estado_anterior:
        print("El equipo ya se encuentra en ese estado")
        return

    equipo_encontrado["estado"] = nuevo_estado
    equipo_encontrado.setdefault("bitacora", []).append({
        "fecha": datetime.now().strftime("%d/%m/%Y-%H:%M"),
        "observacion": f"Estado cambiado de {estado_anterior} a {nuevo_estado}"
    })

    guardar_datos()
    print(f"Estado del equipo {id_equipo} actualizado a {nuevo_estado}")


def listar_equipos():
    if len(equipos) == 0:
        print("No hay equipos registrados")
        return

    print("\nLISTA DE EQUIPOS\n")

    for equipo in equipos:
        nombre_cliente = obtener_nombre_cliente(equipo["id_cliente"])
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


def buscar_equipo():
    if not equipos:
        print("No hay equipos registrados")
        return

    dato = input("Ingrese ID del equipo, nombre, marca o modelo: ").strip()

    if not dato:
        print("Debe ingresar un dato para buscar")
        return

    dato = dato.casefold()

    resultados = [
        equipo
        for equipo in equipos
        if any(
            dato in str(equipo[campo]).casefold()
            for campo in ("id_equipo", "nombre", "marca", "modelo", "estado")
        )
    ]

    if not resultados:
        print("No se encontraron equipos")
        return

    print("\nRESULTADOS DE BUSQUEDA\n")
    for equipo in resultados:
        nombre_cliente = obtener_nombre_cliente(equipo["id_cliente"])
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



def ver_bitacora():
    if not equipos:
        print("No hay equipos registrados")
        return

    try:
        id_equipo = int(input("ID del equipo: "))
    except ValueError:
        print("El ID debe ser un número")
        return

    equipo_encontrado = None

    for equipo in equipos:
        if equipo["id_equipo"] == id_equipo:
            equipo_encontrado = equipo
            break

    if equipo_encontrado is None:
        print("No existe un equipo con ese ID")
        return

    bitacora = equipo_encontrado.get("bitacora", [])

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

