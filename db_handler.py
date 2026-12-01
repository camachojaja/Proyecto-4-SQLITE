# Proyecto: Dine de one nodo - Unidad 4
"""Persistencia relacional, consultas JOIN y reconstrucción del grafo."""

import math
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

from excepciones import BaseDatosError, ConexionInvalidaError
from grafos import Grafo

RUTA_DB = Path(__file__).with_name("nodos.db")
ESQUEMA = """
CREATE TABLE IF NOT EXISTS nodos (
    id_nodo INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL UNIQUE CHECK(length(trim(nombre)) > 0)
);
CREATE TABLE IF NOT EXISTS conexiones (
    id_conexion INTEGER PRIMARY KEY,
    id_origen INTEGER NOT NULL REFERENCES nodos(id_nodo),
    id_destino INTEGER NOT NULL REFERENCES nodos(id_nodo),
    peso REAL NOT NULL CHECK(peso > 0),
    CHECK(id_origen < id_destino),
    UNIQUE(id_origen, id_destino)
);
"""
JOIN_CONEXIONES = """
SELECT o.nombre AS Origen, d.nombre AS Destino, c.peso AS Peso
FROM conexiones AS c
JOIN nodos AS o ON c.id_origen = o.id_nodo
JOIN nodos AS d ON c.id_destino = d.id_nodo
ORDER BY o.nombre, d.nombre
"""
EstadoRed = tuple[Grafo, pd.DataFrame, pd.DataFrame]


def conectar(ruta: Path = RUTA_DB) -> sqlite3.Connection:
    """Abre SQLite con comprobación de claves foráneas."""
    conexion = sqlite3.connect(ruta)
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


def inicializar_bd(ruta: Path = RUTA_DB) -> None:
    """Crea las tablas normalizadas si todavía no existen."""
    try:
        with closing(conectar(ruta)) as conexion, conexion:
            conexion.executescript(ESQUEMA)
    except sqlite3.IntegrityError as error:
        raise ConexionInvalidaError(str(error)) from error
    except sqlite3.DatabaseError as error:
        raise BaseDatosError(str(error)) from error


def obtener_id(conexion: sqlite3.Connection, nombre: str) -> int:
    """Inserta un nodo nuevo o recupera su identificador existente."""
    conexion.execute(
        "INSERT INTO nodos(nombre) VALUES (?) "
        "ON CONFLICT(nombre) DO NOTHING", (nombre,),
    )
    fila = conexion.execute(
        "SELECT id_nodo FROM nodos WHERE nombre = ?", (nombre,),
    ).fetchone()
    return int(fila[0])


def leer_estado(conexion: sqlite3.Connection) -> EstadoRed:
    """Obtiene registros mediante JOIN y reconstruye el grafo en RAM."""
    filas = conexion.execute(JOIN_CONEXIONES).fetchall()
    nombres = conexion.execute(
        "SELECT nombre AS Nodo FROM nodos ORDER BY nombre"
    ).fetchall()
    grafo = Grafo()
    for origen, destino, peso in filas:
        grafo.agregar_conexion(origen, destino, peso)
    nodos = pd.DataFrame(nombres, columns=["Nodo"])
    tramos = pd.DataFrame(filas, columns=["Origen", "Destino", "Peso"])
    return grafo, nodos, tramos


def cargar_red(ruta: Path = RUTA_DB) -> EstadoRed:
    """Carga las tablas y el grafo para una sesión de Streamlit."""
    try:
        with closing(conectar(ruta)) as conexion, conexion:
            conexion.execute("BEGIN")
            return leer_estado(conexion)
    except sqlite3.IntegrityError as error:
        raise ConexionInvalidaError(str(error)) from error
    except sqlite3.DatabaseError as error:
        raise BaseDatosError(str(error)) from error


def registrar_conexion(origen: str, destino: str, peso: float,
                       reemplazar: bool = False,
                       ruta: Path = RUTA_DB) -> EstadoRed:
    """Guarda un tramo válido y devuelve el estado actualizado."""
    origen = origen.strip().upper()
    destino = destino.strip().upper()
    if not origen or not destino or origen == destino:
        raise ConexionInvalidaError("Indica dos nodos distintos y no vacíos.")
    if not math.isfinite(peso) or peso <= 0:
        raise ValueError("El peso debe ser positivo y finito.")
    try:
        with closing(conectar(ruta)) as conexion, conexion:
            conexion.execute("BEGIN IMMEDIATE")
            a = obtener_id(conexion, origen)
            b = obtener_id(conexion, destino)
            a, b = sorted((a, b))
            sql = ("INSERT INTO conexiones(id_origen, id_destino, peso) "
                   "VALUES (?, ?, ?)")
            if reemplazar:
                sql += (" ON CONFLICT(id_origen, id_destino) "
                        "DO UPDATE SET peso = excluded.peso")
            conexion.execute(sql, (a, b, peso))
            return leer_estado(conexion)
    except sqlite3.IntegrityError as error:
        raise ConexionInvalidaError(
            "Conexión duplicada o inválida. Para cambiar su peso, "
            "activa la opción de actualizar."
        ) from error
    except sqlite3.DatabaseError as error:
        raise BaseDatosError(str(error)) from error
