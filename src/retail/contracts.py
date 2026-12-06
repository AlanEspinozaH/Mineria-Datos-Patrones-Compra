import json
import math

import numpy as np
import pandas as pd

from .project import settings

SPEC = settings()
RAW = SPEC["dataset"]["columns"]
FEATURES = SPEC["clustering"]["extended"]
RULE = ["antecedents", "consequents", "support", "confidence", "lift",
        "support_count", "antecedent_count", "consequent_count", "n_baskets"]
SCHEMAS = {
    "transactions_clean": RAW + ["TotalPrice"],
    "customer_features": ["CustomerID"] + FEATURES,
    "customer_segments": ["CustomerID", "Cluster"],
    "global_rules": RULE,
    "segment_rules": ["Cluster"] + RULE,
}
TEXT = {"InvoiceNo", "StockCode", "Description", "CustomerID", "Country", "Cluster",
        "antecedents", "consequents", "InvoiceDate"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def items(value):
    decoded = json.loads(value)
    require(isinstance(decoded, list) and bool(decoded)
            and all(isinstance(x, str) and x.strip() for x in decoded)
            and decoded == sorted(set(decoded)), "Itemset JSON inválido")
    return tuple(decoded)


def read_table(folder, name):
    cols = SCHEMAS[name]
    df = pd.read_csv(folder / (name + ".csv"), keep_default_na=False,
                     dtype={k: "string" for k in cols if k in TEXT})
    require(set(cols) <= set(df), f"Columnas faltantes en {name}")
    for col in cols:
        if col in TEXT and col != "Description":
            require(df[col].str.strip().ne("").all(), f"Texto vacío en {col}")
        elif col not in TEXT:
            df[col] = pd.to_numeric(df[col], errors="raise")
            require(np.isfinite(df[col]).all(), f"Valor no finito en {col}")
    return df


def validate_inputs(folder):
    tx, features, segments = [read_table(folder, name) for name in list(SCHEMAS)[:3]]
    require(not tx.empty and tx.Quantity.gt(0).all() and tx.Quantity.mod(1).eq(0).all()
            and tx.UnitPrice.gt(0).all() and not tx.InvoiceNo.str.upper().str.startswith("C").any(),
            "Compra inválida")
    require(np.allclose(tx.TotalPrice, tx.Quantity * tx.UnitPrice, rtol=0, atol=1e-7),
            "TotalPrice inconsistente")
    dates = pd.to_datetime(tx.InvoiceDate, format="%Y-%m-%dT%H:%M:%S", errors="raise")
    require(dates.lt(pd.Timestamp(SPEC["population"]["reference_date"])).all(), "Fecha fuera del corte")
    require(tx.groupby("InvoiceNo").CustomerID.nunique().eq(1).all(), "Factura con varios clientes")
    for frame in [features, segments]:
        require(frame.CustomerID.is_unique and set(frame.CustomerID) == set(tx.CustomerID),
                "Cobertura o unicidad de clientes incorrecta")
    require(features.Recency.ge(0).all() and features.RepeatRate.between(0, 1).all(),
            "Recency o RepeatRate fuera de rango")
    grouped = tx.groupby("CustomerID")
    f = features.set_index("CustomerID").sort_index()
    expected = pd.DataFrame(index=f.index)
    expected["Recency"] = (pd.Timestamp(SPEC["population"]["reference_date"]) -
                           dates.groupby(tx.CustomerID).max().dt.normalize()).dt.days
    expected["Frequency"] = grouped.InvoiceNo.nunique()
    expected["Monetary"] = grouped.TotalPrice.sum()
    expected["AverageTicket"] = expected.Monetary / expected.Frequency
    visits = tx.groupby(["CustomerID", "StockCode"]).InvoiceNo.nunique()
    expected["ProductDiversity"] = grouped.StockCode.nunique()
    expected["BasketSize"] = visits.groupby(level=0).sum() / expected.Frequency
    expected["RepeatRate"] = visits.gt(1).groupby(level=0).mean()
    for key in FEATURES:
        require(np.allclose(f[key], expected[key], atol=1e-7, rtol=1e-10), f"{key} inconsistente")
    return tx.merge(segments, on="CustomerID", validate="many_to_one")


def validate_rules(table, tx, segmented=False):
    # Índice invertido: verificar conteos sin recorrer todas las facturas por regla.
    groups = dict(tuple(tx.groupby("Cluster"))) if segmented else {"global": tx}
    indices = {}
    for label, group in groups.items():
        index = group.groupby("StockCode").InvoiceNo.agg(set).to_dict()
        indices[label] = group.InvoiceNo.nunique(), index
    seen = set()
    for row in table.itertuples():
        a, b = items(row.antecedents), items(row.consequents)
        label = row.Cluster if segmented else "global"
        require(label in groups and set(a).isdisjoint(b), "Segmento o regla inválidos")
        key = (label, a, b)
        require(key not in seen, "Regla duplicada")
        seen.add(key)
        total, index = indices[label]
        left = set.intersection(*(index.get(x, set()) for x in a))
        right = set.intersection(*(index.get(x, set()) for x in b))
        joint = len(left & right)
        require((row.n_baskets, row.antecedent_count, row.consequent_count, row.support_count)
                == (total, len(left), len(right), joint) and joint > 0, "Conteos incorrectos")
        confidence = joint / len(left)
        expected = (joint / total, confidence, confidence * total / len(right))
        require(all(math.isclose(x, y, rel_tol=1e-7, abs_tol=1e-9)
                    for x, y in zip((row.support, row.confidence, row.lift), expected)),
                "Métricas de regla inconsistentes")


def validate_bundle(folder):
    joined = validate_inputs(folder)
    for name in ["global_rules", "segment_rules"]:
        validate_rules(read_table(folder, name), joined, name == "segment_rules")
    return joined.InvoiceNo.nunique()
