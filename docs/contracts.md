# Contratos de intercambio · v1

Todos los CSV se escriben con cabecera, UTF-8, coma, punto decimal y sin índice. Usar comillas CSV para campos JSON. Leer identificadores como texto incluso si tienen ceros iniciales. Los ejemplos de tests/fixtures/synthetic son inventados. En UCI, publicar los cinco CSV principales y rules_comparison.csv juntos bajo data/processed/ para una misma configuración y población. Guardar copia o huella de cada salida en la corrida del productor antes de entregar. Otras tablas de diagnóstico viven en la corrida. El traspaso entre máquinas se hace ejecutando la rama integrada o compartiendo CSV y manifiesto por el canal privado del equipo. Un PR de código por sí solo no transfiere CSV ignorados.

| Artefacto y grano | Produce → consume | Campos y reglas |
|---|---|---|
| transactions_clean.csv · línea de compra | I1 → I2/I3/I4 | InvoiceNo, StockCode, Description, Quantity, InvoiceDate, UnitPrice, CustomerID, Country, TotalPrice. Claves texto no vacías; Description puede faltar. Fecha local ISO YYYY-MM-DDTHH:MM:SS; Quantity entero positivo; precios numéricos en GBP. TotalPrice = Quantity × UnitPrice. Una factura pertenece a un solo cliente. La pareja factura–producto puede repetirse. |
| customer_features.csv · cliente | I1 → I2/I4 | CustomerID único más las siete variables definidas abajo. Exactamente los clientes de las compras válidas. |
| customer_segments.csv · cliente | I2 → I4 | CustomerID único, Cluster texto, incluido -1 para ruido. Una sola partición seleccionada por entrega. Registrar modelo y huella de la matriz. |
| global_rules.csv · regla dirigida | I3 → I4 | antecedents, consequents, support, confidence, lift, support_count, antecedent_count, consequent_count, n_baskets. Lados disjuntos y no vacíos; arrays JSON de códigos únicos ordenados. |
| segment_rules.csv · segmento y regla | I4 → I4 | Cluster y los mismos campos de reglas; denominador local. Solo reglas que pasan filtros de descubrimiento en producción. |
| rules_comparison.csv · segmento, regla y ámbito | I4 → 05/paper | Cluster, antecedents, consequents, scope (segment/rest/global), cuatro conteos y tres métricas anteriores, passes booleano y delta_conf_vs_rest en la fila segment. Tres filas por candidata y segmento estudiado. Métricas indefinidas se dejan vacías. |

## Población y variables

Todos los países. En orden, clasificar por primer motivo excluyente: factura cancelada (prefijo C, sin distinguir mayúsculas), clave cliente/factura/producto ausente, fecha/país inválidos o ausentes, cantidad no entera o ≤0, precio no finito o ≤0. Perfilar filas idénticas y códigos administrativos antes de decidir exclusiones adicionales; en v1 conservar las líneas restantes y documentar posibles sesgos. Para cestas, colapsar repeticiones de StockCode dentro de la factura. Para importes, sumar cantidades por línea. Conservar compras de un solo producto y clientes con una sola compra. Fijar fecha de referencia posterior a la última compra del historial descriptivo.

| Variable | Cálculo en compras válidas de un cliente |
|---|---|
| Recency | Días calendario entre fecha de referencia del TOML y fecha de última compra |
| Frequency | Número de facturas distintas |
| Monetary | Suma de TotalPrice, en GBP; gasto bruto de las compras retenidas |
| AverageTicket | Monetary / Frequency |
| ProductDiversity | Número de StockCode distintos |
| BasketSize | Media de productos distintos por factura |
| RepeatRate | Fracción de productos distintos que aparecen en dos o más facturas del cliente |

## Diagnósticos de la guía

| CSV | Grano | Columnas mínimas |
|---|---|---|
| data_quality_report | etapa/motivo excluyente | step,reason,n_before,n_removed,n_after |
| clustering_metrics | corrida y modelo | run_id,model,representation,parameters_json,seed,n_customers,n_noise,coverage,silhouette,db,ch,seconds |
| segment_profiles | segmento y variable | Cluster,feature,n_customers,median,q25,q75 |
| frequent_itemsets | umbral e itemset | min_support,items,support_count,n_baskets,support |
| algorithm_benchmark | configuración y repetición | algorithm,min_support,max_len,repetition,n_baskets,n_items,n_itemsets,n_rules,seconds |

Una tabla de reglas vacía con cabecera es una salida válida. Los diagnósticos y la tabla comparativa están especificados para fase 2. El verificador automatizado de fase 1 cubre los cinco CSV principales. Para modificaciones del esquema seguir CONTRIBUTING.md.
