# Instrucciones para Codex y colaboradores

Trabajar en la rama y cuaderno del responsable. Consultar README.md, docs/contracts.md, docs/protocol.md y config/experiment.toml antes de modificar entradas o umbrales. Implementar funciones reutilizables en src/retail y mantener los cuadernos como consumidores. Usar pathlib y rutas relativas a la raíz descubierta, Python 3.11 y semillas del TOML.

Separar datos ficticios y UCI con los modos declarados. Preservar data/raw y los identificadores de texto. Conservar conteos y unidades. Verificar cruces muchos-a-uno y población global antes de comparar. Registrar parámetros efectivos, versiones, hashes y revisión de código. Citar únicamente corridas reales en el paper.

Para cambios de contrato aplicar CONTRIBUTING.md. Ejecutar pruebas con python -m unittest discover -s tests -v y python scripts/smoke_notebooks.py. En esta fase mantener alcance de infraestructura y cuatro participantes. Respetar la propiedad de cada sección y coordinar cambios compartidos en PR.
