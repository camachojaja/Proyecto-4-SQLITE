# Dine de one nodo — Proyecto 4

Programación III · Unidad 4 · Migración a SQLite

Este programa permite registrar conexiones entre ubicaciones y encontrar el
camino de menor costo. Es una continuación del Proyecto 3: conserva el grafo
bidireccional y Dijkstra, pero ahora los datos se guardan en SQLite en lugar
de un archivo CSV. Se incluyeron las seis ubicaciones y siete conexiones del
repositorio original.

## Herramientas

- Python 3.11 recomendado; capa de datos probada con Python 3.13.5.
- Streamlit: interfaz web.
- pandas: presentación de tablas desde la capa de datos.
- sqlite3: base de datos local, incluido con Python.
- flake8: comprobación de estilo y calidad del código.
- DBeaver: gestor sugerido para inspeccionar la base de datos local.

## Ejecución en Windows

Abre PowerShell dentro de esta carpeta y ejecuta:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-dev.txt
.\.venv\Scripts\python -m streamlit run app.py
```

El comando equivalente con el entorno activado es `streamlit run app.py`.

## Cómo funciona

En la barra lateral se puede registrar una conexión con origen, destino y
peso positivo. Si se desea cambiar un peso, se marca la opción de actualizar.
En Ruta más corta se seleccionan los nodos disponibles y se calcula la ruta.
En Red actual se muestran las tablas de nodos y conexiones. Al guardar, se
actualiza la sesión con los datos de SQLite. El botón Recargar red permite
obtener los cambios realizados desde otra sesión.

## Organización

- `app.py`: interfaz, validaciones visuales y estado de la sesión.
- `db_handler.py`: esquema SQLite, consultas JOIN, pandas y persistencia.
- `grafos.py`: clase Grafo y algoritmo de Dijkstra del proyecto anterior.
- `excepciones.py`: errores específicos del sistema.
- `nodos.db`: base de datos con los registros originales.
- `test_proyecto.py`: pruebas de rutas, persistencia y validación.

La tabla `nodos` guarda cada ubicación una sola vez. La tabla `conexiones`
contiene dos llaves foráneas y el peso. Las conexiones son bidireccionales:
se guarda una sola fila por par de nodos, ordenado por identificador. El JOIN
recupera ambos nombres para reconstruir el grafo. Se usan parámetros `?`,
transacciones, restricciones y comprobación de llaves foráneas.

## Verificación

Antes de agregar datos nuevos a la base de entrega, ejecutar:

```powershell
.\.venv\Scripts\python -m unittest -v
.\.venv\Scripts\python -m flake8 .
```

Ruta de ejemplo: ZAPOPAN → TLAJOMULCO → EL SALTO, costo 43.

En DBeaver, crear una conexión SQLite, seleccionar `nodos.db` y abrir las
tablas `nodos` y `conexiones`. En el editor SQL se puede ejecutar:

```sql
SELECT o.nombre AS origen, d.nombre AS destino, c.peso
FROM conexiones c
JOIN nodos o ON c.id_origen = o.id_nodo
JOIN nodos d ON c.id_destino = d.id_nodo;
```

También se puede revisar `PRAGMA foreign_key_check;` (sin filas significa que
no se encontraron referencias inválidas) y `PRAGMA integrity_check;`.

## Conclusión del curso (borrador para personalizar)

Durante Programación III aprendí a organizar un programa en módulos,
trabajar con grafos y aplicar Dijkstra para resolver problemas de rutas.
También aprendí a manejar errores, crear una interfaz y guardar información
con una base de datos. Me pareció interesante ver cómo un mismo proyecto
puede mejorar a lo largo de las unidades. Considero que puedo seguir
practicando las consultas SQL y las pruebas de código. Me gustaría contar
con más ejemplos prácticos para reforzar los temas que resultan difíciles.
