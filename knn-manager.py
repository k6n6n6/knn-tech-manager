import logica


#DASHBOARD:

def dashboard_resumen():
    datos = logica.resumen()

    print("\n======DASHBOARD RESUMEN======\n")
    print(f"Clientes Registrados: {datos['clientes']}")
    print(f"Equipos Registrados: {datos['equipos']}")

    print("\n===ESTADO DE EQUIPOS===\n")
    for estado in logica.ESTADOS:
        print(f"Equipos {estado}: {datos['por_estado'][estado]}")


#FUNCIONES PARA CLIENTES:

def agregar_cliente():
    nombre = input("Nombre del cliente: ")
    telefono = input("Telefono: ")
    correo = input("Correo: ")
    try:
        cliente = logica.crear_cliente(nombre, telefono, correo)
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
    lista = logica.obtener_clientes()

    if not lista:
        print("No hay clientes registrados")
        return

    print("\nLISTA DE CLIENTES:\n")
    for cliente in lista:
        mostrar_cliente(cliente)


def buscar_cliente():
    if not logica.obtener_clientes():
        print("No hay clientes registrados")
        return

    dato = input("Ingrese ID, nombre, telefono o correo: ")

    try:
        resultados = logica.buscar_clientes(dato)
    except ValueError as error:
        print(f"Error: {error}")
        return

    if not resultados:
        print("No se encontraron clientes")
        return

    print("\nRESULTADOS DE BUSQUEDA\n")
    for cliente in resultados:
        mostrar_cliente(cliente)


#FUNCIONES PARA EQUIPOS:

def agregar_equipo():
    if not logica.obtener_clientes():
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
        equipo = logica.crear_equipo(id_cliente, nombre, marca, modelo, observacion)
    except ValueError as error:
        print(f"Error al crear equipo: {error}")
        return

    nombre_cliente = logica.obtener_nombre_cliente(id_cliente)
    print(f"Equipo {equipo['id_equipo']} - {equipo['nombre']} agregado correctamente para: {nombre_cliente}")


def mostrar_equipo(equipo):
    nombre_cliente = logica.obtener_nombre_cliente(equipo['id_cliente'])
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


def agregar_observacion():
    if not logica.obtener_equipos():
        print("No hay equipos registrados")
        return

    try:
        id_equipo = int(input("ID del equipo: "))
    except ValueError:
        print("El ID debe ser un número")
        return

    observacion = input("Ingrese la observación: ")

    try:
        logica.registrar_observacion(id_equipo, observacion)
    except ValueError as error:
        print(f"Error al registrar la observación: {error}")
        return

    print(f"Observación agregada al equipo {id_equipo} correctamente")


def cambiar_estado_equipo():
    if not logica.obtener_equipos():
        print("No hay equipos registrados")
        return

    try:
        id_equipo = int(input("ID del equipo: "))
    except ValueError:
        print("El ID debe ser un número")
        return

    equipo = logica.buscar_equipo_por_id(id_equipo)
    if equipo is None:
        print("No existe un equipo con ese ID")
        return

    print(f"Estado actual: {equipo['estado']}")
    print("Seleccione el nuevo estado:")
    for numero, estado in enumerate(logica.ESTADOS, start=1):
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

        if not 1 <= opcion_estado <= len(logica.ESTADOS):
            print("Opción inválida")
            continue

        break

    nuevo_estado = logica.ESTADOS[opcion_estado - 1]

    try:
        logica.cambiar_estado(id_equipo, nuevo_estado)
    except ValueError as error:
        print(f"Error al cambiar el estado: {error}")
        return

    print(f"Estado del equipo {id_equipo} actualizado a {nuevo_estado}")


def listar_equipos():
    lista = logica.obtener_equipos()

    if not lista:
        print("No hay equipos registrados")
        return

    print("\nLISTA DE EQUIPOS\n")
    for equipo in lista:
        mostrar_equipo(equipo)


def buscar_equipo():
    if not logica.obtener_equipos():
        print("No hay equipos registrados")
        return

    dato = input("Ingrese ID del equipo, nombre, marca, modelo, estado o cliente: ")

    try:
        resultados = logica.buscar_equipos(dato)
    except ValueError as error:
        print(f"Error al buscar: {error}")
        return

    if not resultados:
        print("No se encontraron equipos")
        return

    print("\nRESULTADOS DE BUSQUEDA\n")
    for equipo in resultados:
        mostrar_equipo(equipo)


def ver_bitacora():
    if not logica.obtener_equipos():
        print("No hay equipos registrados")
        return

    try:
        id_equipo = int(input("ID del equipo: "))
    except ValueError:
        print("El ID debe ser un número")
        return

    try:
        bitacora = logica.obtener_bitacora(id_equipo)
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

def main():
    logica.cargar_datos()

    while True:
        print("\n====== knn. TECH-MANAGER ======")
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


if __name__ == "__main__":
    main()
