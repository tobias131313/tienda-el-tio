"""Arma promos.json con los combos activos de Vendita (promos por cantidad, ej. "3 x $2.500" mezclando sabores).

Uso:
    VENDITA_USUARIO=... VENDITA_CLAVE=... python3 herramientas/promos_desde_vendita.py stock_hoy.csv promos.json

- Solo lectura. Usuario y clave salen de variables de entorno, nunca de archivos.
- stock_hoy.csv (descarga diaria de Vendita) se usa para pasar de producto de Vendita a código de barras. No va en este repositorio.
- Solo entran los combos de un único grupo (N unidades de una lista de productos a un precio). Los demás se informan y se saltean.
- Si Vendita no responde, el script falla sin tocar promos.json.
"""
import csv
import json
import os
import sys
import urllib.request

B = "https://gestion.venditaenlinea.com"
EMPRESA = 380


def main(csv_path, salida):
    u, c = os.environ.get("VENDITA_USUARIO"), os.environ.get("VENDITA_CLAVE")
    if not u or not c:
        sys.exit("FALTA: variables VENDITA_USUARIO / VENDITA_CLAVE")
    body = json.dumps({"UserName": u, "Password": c, "RolId": "1"}).encode()
    r = urllib.request.urlopen(urllib.request.Request(B + "/api/cuentas/login", body, {"Content-Type": "application/json"}), timeout=60)
    tok = json.load(r)["token"]
    r = urllib.request.urlopen(urllib.request.Request(f"{B}/api/Combos/mostrartodos?EmpresaID={EMPRESA}", headers={"Authorization": "Bearer " + tok}), timeout=120)
    combos = json.load(r)

    ean_de = {}
    with open(csv_path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["discontinuado"] != "True" and row["ean"].strip():
                ean_de[str(row["productoId"])] = row["ean"].strip()

    promos = []
    for co in combos:
        grupos = [g for g in (co.get("combo_Grupos") or []) if not g.get("borrar")]
        if co.get("borrar") or not co.get("activo") or not (co.get("monto") or 0) > 0:
            continue
        if len(grupos) != 1:
            print(f"Salteado (más de un grupo): {co.get('nombre')}")
            continue
        g = grupos[0]["grupo"]
        cant = int(g.get("cantidad") or 0)
        eans = [ean_de[str(p["productoId"])] for p in (g.get("productos_Grupo") or [])
                if p.get("activo") and not p.get("borrar") and str(p["productoId"]) in ean_de]
        if cant < 2 or not eans or g.get("admiteDecimales"):
            print(f"Salteado (no es promo por cantidad): {co.get('nombre')}")
            continue
        promos.append({"n": (co.get("nombre") or "").strip(), "e": sorted(eans), "c": cant, "p": int(round(co["monto"]))})

    promos.sort(key=lambda x: x["n"])
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(promos, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    print(f"{len(promos)} promos")


if __name__ == "__main__":
    main(*sys.argv[1:3])
