"""Pone en productos.json los precios de Vendita del día y suma los productos nuevos.

Uso:
    python3 herramientas/precios_desde_vendita.py stock_hoy.csv productos.json

- stock_hoy.csv: descarga diaria de Vendita (bajar_vendita.py). Tiene costos: NO va en este repositorio.
- El precio de cada producto de la tienda pasa a ser el de Vendita (redondeado hacia arriba al peso).
- Se agregan los productos activos de Vendita que la tienda no tiene, salvo: rubros internos, precio menor a
  $100 (costos provisorios), códigos de balanza (20xxxxx) y códigos cortos (hacen falta los gramos por toque).
- Los productos que Vendita dio de baja o ya no tiene se sacan de la tienda.
"""
import csv
import json
import math
import os
import sys

EXCLUIR_RUBROS = {"Cigarrillos", "Combos/Promociones internas", "SIN CLASIFICAR"}
RUBRO_ALIAS = {"panaderia": "Panificados"}
PRECIO_MINIMO = 100


def clave(codigo):
    return (codigo or "").strip().lstrip("0")


def main(csv_path, salida):
    with open(salida, encoding="utf-8") as f:
        d = json.load(f)
    activos = {}
    with open(csv_path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["discontinuado"] == "True":
                continue
            try:
                precio = float(r["precio_venta"] or 0)
            except ValueError:
                continue
            for c in [r["ean"], r["codigoInterno"]] + (r["otros_codigos"] or "").split("|"):
                if clave(c):
                    activos.setdefault(clave(c), (r, precio))

    cambios = bajas = 0
    productos = []
    for p in d["p"]:
        hit = activos.get(clave(p[0]))
        if not hit:
            bajas += 1
            continue
        precio = hit[1]
        if precio >= PRECIO_MINIMO and int(math.ceil(precio)) != p[3]:
            p[3] = int(math.ceil(precio))
            cambios += 1
        productos.append(p)

    en_tienda = {clave(p[0]) for p in productos}
    nuevos = 0
    vistos = set()
    with open(csv_path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ean = r["ean"].strip()
            k = clave(ean)
            if r["discontinuado"] == "True" or not k or k in en_tienda or k in vistos:
                continue
            rubro = RUBRO_ALIAS.get(r["rubro"].strip(), r["rubro"].strip())
            precio = float(r["precio_venta"] or 0)
            if rubro in EXCLUIR_RUBROS or rubro not in d["r"] or precio < PRECIO_MINIMO:
                continue
            if len(ean) < 8 or (len(ean) == 7 and ean.startswith("20")):
                continue
            vistos.add(k)
            productos.append([ean, r["nombre"].strip(), d["r"].index(rubro), int(math.ceil(precio)), 0, -1, ""])
            nuevos += 1

    productos.sort(key=lambda p: p[1].lower())
    carpeta = os.path.join(os.path.dirname(os.path.abspath(salida)), "fotos")
    hay = {n[:-4] for n in os.listdir(carpeta) if n.endswith(".jpg")} if os.path.isdir(carpeta) else set()
    d["p"] = productos
    d["f"] = sorted(p[0] for p in productos if p[0] in hay)
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, separators=(",", ":"))
    print(f"{len(productos)} productos: {cambios} precios cambiados, {nuevos} nuevos, {bajas} sacados")


if __name__ == "__main__":
    main(*sys.argv[1:3])
