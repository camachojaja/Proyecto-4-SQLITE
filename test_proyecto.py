"""Pruebas de persistencia y rutas sin modificar la base de entrega."""

import tempfile
import unittest
from pathlib import Path

from db_handler import cargar_red, inicializar_bd, registrar_conexion
from excepciones import ConexionInvalidaError, RutaNoEncontradaError


class PruebasProyecto(unittest.TestCase):
    """Verifica la integración de las capas de datos y del grafo."""

    def setUp(self) -> None:
        self.temporal = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporal.cleanup)
        self.ruta = Path(self.temporal.name) / "prueba.db"
        inicializar_bd(self.ruta)

    def test_persistencia_y_dijkstra(self) -> None:
        registrar_conexion(" A ", "b", 2, ruta=self.ruta)
        registrar_conexion("B", "C", 3, ruta=self.ruta)
        registrar_conexion("A", "C", 9, ruta=self.ruta)
        grafo, nodos, tramos = cargar_red(self.ruta)
        self.assertEqual(grafo.dijkstra("A", "C"), (5, ["A", "B", "C"]))
        self.assertEqual(len(nodos), 3)
        self.assertEqual(len(tramos), 3)

    def test_duplicado_y_actualizacion(self) -> None:
        registrar_conexion("A", "B", 2, ruta=self.ruta)
        with self.assertRaises(ConexionInvalidaError):
            registrar_conexion("B", "A", 8, ruta=self.ruta)
        grafo, _, tramos = registrar_conexion(
            "B", "A", 8, reemplazar=True, ruta=self.ruta,
        )
        self.assertEqual(grafo.peso("A", "B"), 8)
        self.assertEqual(len(tramos), 1)

    def test_entradas_invalidas(self) -> None:
        for a, b in [(" ", "B"), ("A", "A")]:
            with self.assertRaises(ConexionInvalidaError):
                registrar_conexion(a, b, 2, ruta=self.ruta)
        for peso in [0, -1, float("inf"), float("nan")]:
            with self.assertRaises(ValueError):
                registrar_conexion("A", "B", peso, ruta=self.ruta)
        _, nodos, tramos = cargar_red(self.ruta)
        self.assertTrue(nodos.empty)
        self.assertTrue(tramos.empty)

    def test_sin_ruta(self) -> None:
        registrar_conexion("A", "B", 2, ruta=self.ruta)
        grafo, _, _ = registrar_conexion("C", "D", 3, ruta=self.ruta)
        with self.assertRaises(RutaNoEncontradaError):
            grafo.dijkstra("A", "D")

    def test_datos_originales(self) -> None:
        conexiones = [
            ("GUADALAJARA", "ZAPOPAN", 12.5),
            ("GUADALAJARA", "TLAQUEPAQUE", 9),
            ("ZAPOPAN", "TLAJOMULCO", 28),
            ("TLAQUEPAQUE", "TONALA", 8),
            ("TLAQUEPAQUE", "TLAJOMULCO", 18),
            ("TONALA", "EL SALTO", 20),
            ("TLAJOMULCO", "EL SALTO", 15),
        ]
        for origen, destino, peso in conexiones:
            registrar_conexion(origen, destino, peso, ruta=self.ruta)
        grafo, nodos, tramos = cargar_red(self.ruta)
        self.assertEqual(len(nodos), 6)
        self.assertEqual(len(tramos), 7)
        self.assertEqual(grafo.dijkstra("ZAPOPAN", "EL SALTO")[0], 43)
        self.assertEqual(grafo.dijkstra("GUADALAJARA", "EL SALTO")[0], 37)
