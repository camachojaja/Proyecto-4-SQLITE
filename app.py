# Proyecto: Dine de one nodo - Unidad 4
"""Interfaz web para registrar conexiones y consultar rutas óptimas."""

import streamlit as st

from db_handler import cargar_red, inicializar_bd, registrar_conexion
from excepciones import (
    BaseDatosError,
    ConexionInvalidaError,
    NodoNoEncontradoError,
    RutaNoEncontradaError,
)


def inicializar_red() -> None:
    """Carga la red una vez y conserva los resultados en la sesión."""
    if "red" not in st.session_state:
        try:
            inicializar_bd()
            st.session_state.red = cargar_red()
        except BaseDatosError as error:
            st.error(f"Error de base de datos: {error}")
            st.stop()
        except ConexionInvalidaError as error:
            st.warning(str(error))
            st.stop()


def formulario_conexion() -> None:
    """Registra nodos y el tramo que los conecta."""
    with st.sidebar.form("registro"):
        st.subheader("Registrar conexión")
        origen = st.text_input("Origen")
        destino = st.text_input("Destino")
        peso = st.number_input("Peso", min_value=0.01, value=1.0,
                               step=0.01, format="%.2f")
        reemplazar = st.checkbox("Actualizar el peso si la conexión existe")
        enviado = st.form_submit_button("Guardar conexión")
    if enviado:
        try:
            st.session_state.red = registrar_conexion(
                origen.strip(), destino.strip(), peso, reemplazar,
            )
        except ConexionInvalidaError as error:
            st.sidebar.warning(str(error))
        except ValueError as error:
            st.sidebar.warning(str(error))
        except BaseDatosError as error:
            st.sidebar.error(str(error))
        else:
            st.sidebar.success("Conexión guardada en SQLite.")


def formulario_ruta() -> None:
    """Calcula y muestra la secuencia y el costo mínimo."""
    grafo = st.session_state.red[0]
    if not grafo.nodos:
        st.info("Registra una conexión para comenzar.")
        return
    with st.form("ruta"):
        origen_col, destino_col = st.columns(2)
        origen = origen_col.selectbox("Origen", grafo.nodos)
        destino = destino_col.selectbox("Destino", grafo.nodos,
                                        index=len(grafo.nodos) - 1)
        enviado = st.form_submit_button("Calcular ruta")
    if enviado:
        try:
            costo, recorrido = grafo.dijkstra(origen, destino)
        except NodoNoEncontradoError as error:
            st.error(str(error))
        except RutaNoEncontradaError as error:
            st.warning(str(error))
        else:
            st.success(" → ".join(recorrido))
            st.metric("Costo total mínimo", f"{costo:.12g}")


def mostrar_red() -> None:
    """Presenta las tablas de la sesión sin acceder directamente a SQLite."""
    _, nodos, conexiones = st.session_state.red
    st.subheader("Nodos")
    st.dataframe(nodos, hide_index=True)
    st.subheader("Conexiones")
    st.dataframe(conexiones, hide_index=True)


def main() -> None:
    """Organiza las acciones y vistas de la aplicación."""
    st.set_page_config(page_title="Dine de one nodo", layout="wide")
    st.title("Dine de one nodo")
    st.caption("Proyecto 4 · Persistencia relacional con SQLite")
    inicializar_red()
    formulario_conexion()
    st.sidebar.subheader("Nodos existentes")
    for nombre in st.session_state.red[0].nodos:
        st.sidebar.write(nombre)
    if st.sidebar.button("Recargar red"):
        try:
            st.session_state.red = cargar_red()
        except BaseDatosError as error:
            st.sidebar.error(str(error))
        except ConexionInvalidaError as error:
            st.sidebar.warning(str(error))
        else:
            st.rerun()
    ruta, red = st.tabs(["Ruta más corta", "Red actual"])
    with ruta:
        formulario_ruta()
    with red:
        mostrar_red()


if __name__ == "__main__":
    main()
