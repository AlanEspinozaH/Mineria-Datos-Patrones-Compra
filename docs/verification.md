# Verificación de la entrega inicial

| Comprobación realizada | Evidencia de infraestructura |
|---|---|
| Descarga desde UCI y segunda ejecución | El mismo XLSX pasó SHA-256, cabecera, hoja y dimensiones. El segundo arranque reutilizó el archivo existente. |
| Inspección del original completo | 541 909 líneas, ocho columnas, 135 080 CustomerID y 1 454 Description ausentes. Cálculo sobre la entrada sin filtros. Reproducible en el cuaderno 01 con RETAIL_MODE=uci. |
| Entorno Linux | Python 3.11.18; instalación de requirements.txt, pip check y carga de los algoritmos previstos correctas. Versiones resueltas en environment-linux-py311.txt. |
| Pruebas | Nueve pruebas unittest, incluida la protección del XLSX ante corrupción y la reconciliación de los tres ámbitos en el ejemplo sintético. |
| Cuadernos | Los cinco documentos pasaron nbformat y todas sus celdas de código se ejecutaron con las fixtures. Verificación adicional en kernel IPython en proceso. |
| Plataformas | El entorno de prueba restringe el transporte entre procesos del kernel Jupyter. La matriz de GitHub Actions ejecutará la prueba de kernel externo en Windows y Ubuntu al publicar. La sesión hospedada de Colab queda pendiente de prueba por el equipo. |

Las cifras de calidad del archivo original y los controles de la fixture son admisibles para documentar la preparación. Los experimentos de clustering y minería quedan pendientes.
