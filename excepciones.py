"""Excepciones propias del dominio de la red de transporte."""


class RedTransporteError(Exception):
    """Error base de la aplicación."""


class ConexionInvalidaError(RedTransporteError):
    """La conexión no cumple las reglas del grafo."""


class NodoNoEncontradoError(RedTransporteError):
    """El nodo solicitado no existe en el grafo."""


class RutaNoEncontradaError(RedTransporteError):
    """No existe un camino entre el origen y el destino."""


class BaseDatosError(RedTransporteError):
    """No se pudo acceder a SQLite."""
