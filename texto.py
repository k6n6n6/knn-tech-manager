import unicodedata



def sin_acentos(texto):
    """Devuelve el texto en minusculas, sin tildes y con la n en lugar de enie."""
    if texto is None:
        return ""

    descompuesto = unicodedata.normalize("NFD", texto)
    sin_marcas = "".join(
        letra for letra in descompuesto if not unicodedata.combining(letra)
    )

    return sin_marcas.casefold()