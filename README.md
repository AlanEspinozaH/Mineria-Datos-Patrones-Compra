# Retail Intelligence · UNI · CC442

¿La segmentación de clientes permite descubrir asociaciones de productos que el análisis global no destaca? Este repositorio inicia la investigación de cuatro integrantes con cinco cuadernos y contratos v1. Hoy se pueden descargar datos verificados, ejecutar los cuadernos con datos ficticios y comprobar las interfaces. Los modelos, resultados y discusión se desarrollan en la siguiente fase.

## Primer arranque

Extraer el ZIP y abrir la carpeta que contiene este README en VS Code. Instalar Git y Python 3.11. Ejecutar desde esa carpeta.

**Windows · PowerShell** (llamadas directas al entorno, incluso si la activación de scripts está restringida)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe scripts/check_contracts.py
.\.venv\Scripts\python.exe scripts/smoke_notebooks.py
.\.venv\Scripts\python.exe scripts/download_data.py
```

**Ubuntu**

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python scripts/check_contracts.py
python scripts/smoke_notebooks.py
python scripts/download_data.py
```

En VS Code seleccionar el intérprete y kernel de .venv en cada .ipynb. Para JupyterLab usar el ejecutable jupyter-lab del entorno desde la raíz. Requisitos directos fijados en requirements.txt; cada corrida registra las versiones transitivas efectivas. El archivo docs/environment-linux-py311.txt conserva el entorno de verificación como referencia de réplica en Linux.

**Google Colab.** Una vez publicado el repositorio, clonar en un runtime nuevo y cambiar el directorio de trabajo (sustituir USUARIO). Si es privado, usar el mecanismo de acceso de tu equipo. En la primera celda:

```python
!git clone https://github.com/USUARIO/Retail-Intelligence-UNI.git
%cd Retail-Intelligence-UNI
%pip install uv
!uv python install 3.11
!uv venv --seed -p 3.11 .venv
!uv pip install --python .venv/bin/python -r requirements.txt
!.venv/bin/python scripts/smoke_notebooks.py
```

Este recorrido ejecuta todas las celdas en procesos aislados de Python 3.11. Para verificar además el arranque de Jupyter usar scripts/smoke_notebooks.py --jupyter. Para trabajar celda por celda en el kernel hospedado, usar runtime Python 3.11 o 3.12, clonar y ejecutar desde la raíz, instalar con %pip install -r requirements.txt y reiniciar la sesión si Colab lo solicita. Volver a la raíz con %cd tras reiniciar. Conservar manifiestos y cambios antes de cerrar el runtime.

## Datos y modos de ejecución

Daqing Chen (2015), *Online Retail*, UCI, DOI 10.24432/C5BW33, licencia CC BY 4.0. Del 1 dic 2010 al 9 dic 2011. En el libro comprobamos **541 909 líneas**, ocho columnas y **135 080 líneas sin CustomerID** antes de filtrar; las líneas representan artículos facturados. El Excel tiene 23 715 344 bytes. [Ficha oficial](https://archive.ics.uci.edu/dataset/352/online+retail) · [Licencia](https://creativecommons.org/licenses/by/4.0/)

El descargador verifica el SHA-256 del **XLSX** fijado en config/experiment.toml, hoja, columnas y dimensiones. Preserva los bytes originales, acepta un ZIP local con `python scripts/download_data.py --archive ruta/al/archivo.zip`, verifica un original existente y registra origen, hashes y hora UTC en data/raw/source.json. Un hash inesperado detiene la carga. Revisar el origen antes de modificar la huella acordada.

El modo inicial **synthetic** usa tests/fixtures/synthetic. Para UCI establecer `os.environ["RETAIL_MODE"] = "uci"` en el kernel antes de la celda de configuración. El 01 abre el original; los cuadernos posteriores requieren los CSV de sus productores. No hay sustitución automática por datos ficticios. Para verificar la entrega real conjunta ejecutar `python scripts/check_contracts.py --mode uci`. Cada cuaderno crea results/<origen>/<id>/ con parámetros, versiones, hashes de entrada y revisión Git si existe. Usar un árbol de trabajo limpio para resultados citables.

## Trabajo en paralelo

| Responsable | Cuaderno | Primera tarea sin dependencias | Insumo para pasar a datos reales |
|---|---|---|---|
| I1 | 01_preprocessing_eda | Ejecutar descarga, auditar exclusiones y producir primera exportación | Libro verificado |
| I2 | 02_customer_clustering | Probar lectura de features ficticias y diseñar grilla | customer_features de I1 |
| I3 | 03_association_rules | Construir función de cestas y comprobar pares a mano | transactions_clean de I1 |
| I4 | 04_segment_pattern_mining y 05_final_results | Validar uniones y recontar A → B en la fixture | Datos I1, etiquetas I2, reglas y minero I3 |

## Mapa del repositorio

| Ruta | Contenido |
|---|---|
| config/experiment.toml | Parámetros centrales, fuente y versión de contratos |
| src/retail/ | Configuración, trazabilidad, adquisición y validadores reutilizables |
| scripts/ | Descarga, verificación de contratos y ejecución de cuadernos |
| data/raw/, data/processed/ | Original inmutable y exportaciones UCI regenerables |
| notebooks/, tests/ | Cuadernos por etapa, pruebas y ejemplos sintéticos |
| results/ | Manifiestos, tablas y figuras por corrida |
| docs/ | Contratos, diseño previo, tablero, entorno y referencias de coordinación |
| paper/, presentation/ | Manuscrito IEEE por secciones y espacio para presentación |

**Orden de lectura para arrancar:** CONTRIBUTING.md para ramas y PR, docs/contracts.md para interfaces, docs/protocol.md para decisiones científicas y docs/issues.csv para asignaciones. AGENTS.md orienta a Codex. La guía adjunta motivó el flujo KDD, las salidas y el benchmark. El equipo fijó cuatro responsables y dejó la parte interactiva fuera de esta fase.
