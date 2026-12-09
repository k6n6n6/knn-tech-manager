import pytest

import db
import logica

@pytest.fixture
def base_limpia(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "RUTA_DB", tmp_path / "prueba.db")
    db.inicializar()


def test_crear_cliente_guarda_los_datos(base_limpia):
    cliente = logica.crear_cliente("juan perez", "56966123456", "Juan@KNN.com")

    assert cliente["nombre"] == "Juan Perez"
    assert cliente["telefono"] == "+56966123456"
    assert cliente["correo"] == "juan@knn.com"


def test_telefono_duplicado_falla(base_limpia):
    logica.crear_cliente("juan perez", "56966123456", "juan@knn.com")

    with pytest.raises(ValueError, match="registrado por el cliente"):
        logica.crear_cliente("otro nombre", "56966123456", "otro@knn.com")


def test_nombre_vacio_falla(base_limpia):
    with pytest.raises(ValueError, match="no puede estar vac"):
        logica.crear_cliente("   ", "56966123456", "juan@knn.com")


def test_crear_equipo_guarda_la_observacion_inicial(base_limpia):
    cliente = logica.crear_cliente("juan perez", "56966123456", "juan@knn.com")

    equipo = logica.crear_equipo(
        cliente["id"], "notebook lenovo", "lenovo", "ideapad 3", "no enciende"
    )

    assert equipo["id_cliente"] == cliente["id"]
    assert equipo["estado"] == "Ingresado"
    assert len(equipo["bitacora"]) == 1
    assert equipo["bitacora"][0]["observacion"] == "no enciende"


def test_equipo_sin_observacion_nace_con_bitacora_vacia(base_limpia):
    cliente = logica.crear_cliente("juan perez", "56966123456", "juan@knn.com")

    equipo = logica.crear_equipo(cliente["id"], "imperesora hp", "hp", "deskjet")

    assert equipo["bitacora"] == []


def test_equipo_de_cliente_inexistente_falla(base_limpia):
    with pytest.raises(ValueError, match="no existe"):
        logica.crear_equipo(999, "notebook lenovo", "lenovo", "ideapad 3")


def equipo_de_prueba():
    cliente = logica.crear_cliente("juan perez", "56966123456", "juan@knn.com")
    return logica.crear_equipo(cliente["id"], "notebook lenovo", "lenovo", "ideapad 3")


def test_cambiar_estado_actualiza_y_registra_en_bitacora(base_limpia):
    equipo = equipo_de_prueba()

    actualizado = logica.cambiar_estado(equipo["id_equipo"], "Reparando")

    assert actualizado["estado"] == "Reparando"
    assert len(actualizado["bitacora"]) == 1
    assert "Reparando" in actualizado["bitacora"][0]["observacion"]


def test_cambiar_al_mismo_estado_falla(base_limpia):
    equipo = equipo_de_prueba()

    with pytest.raises(ValueError, match="ya se encuentra"):
        logica.cambiar_estado(equipo["id_equipo"], "Ingresado")
        

def test_estado_invalido_falla(base_limpia):
    equipo = equipo_de_prueba()

    with pytest.raises(ValueError, match="inv.lido"):
        logica.cambiar_estado(equipo["id_equipo"], "Volando")


def test_cambiar_estado_de_equipo_inexistente_falla(base_limpia):
    with pytest.raises(ValueError, match="No existe un equipo"):
        logica.cambiar_estado(999, "Reparando")


def test_registrar_observacion_agrega_a_la_bitacora(base_limpia):
    equipo = equipo_de_prueba()

    actualizado = logica.registrar_observacion(equipo["id_equipo"], "pantalla rota")

    assert len(actualizado["bitacora"]) == 1
    assert actualizado["bitacora"][0]["observacion"] == "pantalla rota"


def test_observacion_vacia_falla(base_limpia):
    equipo = equipo_de_prueba()

    with pytest.raises(ValueError, match="no puede estar vac"):
        logica.registrar_observacion(equipo["id_equipo"], "   ")


def test_buscar_equipos_por_estado_parcial(base_limpia):
    equipo = equipo_de_prueba()
    logica.cambiar_estado(equipo["id_equipo"], "Reparando")

    resultados = logica.buscar_equipos("repara")

    assert len(resultados) == 1
    assert resultados[0]["nombre"] == "notebook lenovo"


def test_buscar_equipos_por_nombre_del_cliente(base_limpia):
    equipo_de_prueba()

    assert len(logica.buscar_equipos("juan")) == 1


def test_buscar_equipos_sin_resultados_devuelve_lista_vacia(base_limpia):
    equipo_de_prueba()

    assert logica.buscar_equipos("maria") == []


def test_resumen_cuenta_clientes_equipos_y_estados(base_limpia):
    equipo_de_prueba()

    datos = logica.resumen()

    assert datos["clientes"] == 1
    assert datos["equipos"] == 1
    assert datos["por_estado"]["Ingresado"] == 1
    assert datos["por_estado"]["Entregado"] == 0


def test_resumen_incluye_los_seis_estados_sin_equipos(base_limpia):
    datos = logica.resumen()

    assert len(datos["por_estado"]) == 6
    assert all(total == 0 for total in datos["por_estado"].values())


def test_obtener_clientes_devuelve_todos(base_limpia):
    logica.crear_cliente("juan perez", "56966123456", "juan@knn.com")
    logica.crear_cliente("maria nunez", "", "maria@knn.com")

    assert len(logica.obtener_clientes()) == 2


def test_obtener_equipos_devuelve_todos(base_limpia):
    equipo_de_prueba()

    equipos = logica.obtener_equipos()

    assert len(equipos) == 1
    assert equipos[0]["bitacora"] == []


def test_buscar_clientes_por_nombre_parcial(base_limpia):
    logica.crear_cliente("juan perez", "56966123456", "juan@knn.com")

    assert len(logica.buscar_clientes("juan")) == 1
    assert logica.buscar_clientes("pedro") == []


def test_buscar_clientes_ignora_mayusculas(base_limpia):
    logica.crear_cliente("juan perez", "56966123456", "juan@knn.com")

    assert len(logica.buscar_clientes("JUAN")) == 1


def test_obtener_nombre_cliente(base_limpia):
    cliente = logica.crear_cliente("juan perez", "56966123456", "juan@knn.com")

    assert logica.obtener_nombre_cliente(cliente["id"]) == "Juan Perez"
    assert logica.obtener_nombre_cliente(999) is None


def test_obtener_bitacora(base_limpia):
    equipo = equipo_de_prueba()

    assert logica.obtener_bitacora(equipo["id_equipo"]) == []


def test_obtener_bitacora_de_equipo_inexistente_falla(base_limpia):
    with pytest.raises(ValueError, match="No existe un equipo"):
        logica.obtener_bitacora(999)


# --- validaciones de entrada ---

def test_telefono_con_letras_falla(base_limpia):
    with pytest.raises(ValueError, match="formato"):
        logica.crear_cliente("juan perez", "no es un telefono", "juan@knn.com")


def test_telefono_invalido_falla(base_limpia):
    with pytest.raises(ValueError, match="inv.lido"):
        logica.crear_cliente("juan perez", "123", "juan@knn.com")


def test_correo_sin_punto_en_dominio_falla(base_limpia):
    with pytest.raises(ValueError, match="debe contener un punto"):
        logica.crear_cliente("juan perez", "", "juan@knn")


def test_correo_con_dos_arrobas_falla(base_limpia):
    with pytest.raises(ValueError, match="exactamente un"):
        logica.crear_cliente("juan perez", "", "juan@@knn.com")


def test_correo_sin_usuario_falla(base_limpia):
    with pytest.raises(ValueError, match="no puede tener vac"):
        logica.crear_cliente("juan perez", "", "@knn.com")


def test_correo_con_espacios_falla(base_limpia):
    with pytest.raises(ValueError, match="espacios internos"):
        logica.crear_cliente("juan perez", "", "juan @knn.com")


def test_correo_con_punto_final_falla(base_limpia):
    with pytest.raises(ValueError, match="terminar en punto"):
        logica.crear_cliente("juan perez", "", "juan@knn.")


def test_cliente_sin_contacto_falla(base_limpia):
    with pytest.raises(ValueError, match="Debes indicar al menos"):
        logica.crear_cliente("juan perez", "", "")


def test_correo_duplicado_falla(base_limpia):
    logica.crear_cliente("juan perez", "", "juan@knn.com")

    with pytest.raises(ValueError, match="registrado por el cliente"):
        logica.crear_cliente("otro nombre", "", "juan@knn.com")


def test_equipo_sin_nombre_falla(base_limpia):
    cliente = logica.crear_cliente("juan perez", "56966123456", "juan@knn.com")

    with pytest.raises(ValueError, match="no puede estar vac"):
        logica.crear_equipo(cliente["id"], "   ", "lenovo", "ideapad 3")


def test_buscar_clientes_con_texto_vacio_falla(base_limpia):
    with pytest.raises(ValueError, match="Debe ingresar"):
        logica.buscar_clientes("   ")


def test_buscar_equipos_con_texto_vacio_falla(base_limpia):
    with pytest.raises(ValueError, match="Debe ingresar"):
        logica.buscar_equipos("")


def test_observacion_de_equipo_inexistente_falla(base_limpia):
    with pytest.raises(ValueError, match="No existe un equipo"):
        logica.registrar_observacion(999, "pantalla rota")