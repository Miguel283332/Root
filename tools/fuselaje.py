#!/usr/bin/env python3
"""Forma del fuselaje: secciones, qué cabe dentro y resistencia estimada.

    python3 tools/fuselaje.py       # tabla de cuadernas, comprobación de huecos y resistencia

Todo sale de hardware/design/parametros.json. Cada sección es un rectángulo de esquinas redondeadas; en el morro
y en la cola el radio crece hasta hacerla elíptica o redonda. La resistencia es una estimación, no un ensayo.
"""
from __future__ import annotations

import math

import perf_calc as pc


def _morro(x: float, x0: float, x1: float) -> float:
    """0 en la punta y 1 en x1, con perfil de elipse (punta redonda y sin codo en x1)."""
    if x >= x1:
        return 1.0
    return math.sqrt(max(0.0, 1 - ((x1 - x) / (x1 - x0)) ** 2))


def _cola(x: float, x0: float, x1: float, a: float = 0.35) -> float:
    """1 en x0 y 0 en x1: arranca con una parábola (sin codo) y sigue recta."""
    if x <= x0:
        return 1.0
    s, m = (x - x0) / (x1 - x0), 1 / (1 - a / 2)
    return 1 - m * s * s / (2 * a) if s < a else m * (1 - s)


def seccion(f: dict, x: float) -> tuple[float, float, float, float]:
    """(techo, panza, ancho, radio de esquina) en metros en la estación x."""
    k, r = f["forma"], f["seccion_final_m"] / 2
    m = _morro(x, f["x_morro_m"], k["x_fin_morro_m"])
    zp = k["z_punta_m"]
    if x <= k["x_fin_morro_m"]:
        te, pa, an = zp + (f["z_techo_m"] - zp) * m, zp + (f["z_panza_m"] - zp) * m, f["seccion_max_ancho_m"] * m
    else:
        fin = f["x_final_m"]
        te = r + (f["z_techo_m"] - r) * _cola(x, k["x_cola_techo_m"], fin)
        pa = -r + (f["z_panza_m"] + r) * _cola(x, k["x_cola_panza_m"], fin)
        an = 2 * r + (f["seccion_max_ancho_m"] - 2 * r) * _cola(x, k["x_cola_ancho_m"], fin)
    menor = min(te - pa, an) / 2
    lleno = m if x <= k["x_fin_morro_m"] else _cola(x, k["x_cola_ancho_m"], f["x_final_m"])
    return te, pa, an, menor + (min(k["radio_esquina_m"], menor) - menor) * lleno


def semiancho(f: dict, x: float, z: float) -> float:
    """Semiancho exterior a la altura z (0 fuera de la sección)."""
    te, pa, an, r = seccion(f, x)
    if not pa <= z <= te:
        return 0.0
    d = max(0.0, r - (te - z), r - (z - pa))
    return an / 2 - r + math.sqrt(max(0.0, r * r - d * d))


def perimetro(f: dict, x: float) -> float:
    te, pa, an, r = seccion(f, x)
    return 2 * (te - pa + an) - (8 - 2 * math.pi) * r


def area(f: dict, x: float) -> float:
    te, pa, an, r = seccion(f, x)
    return (te - pa) * an - (4 - math.pi) * r * r


def pendientes_deg(f: dict) -> dict[str, float]:
    """Ángulo máximo con que se cierran techo, panza y costados hacia la cola."""
    n, x0, x1 = 400, f["forma"]["x_fin_morro_m"], f["x_final_m"]
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    s = [seccion(f, x) for x in xs]
    dx = (x1 - x0) / n
    g = lambda i, k: max(abs(b[i] - a[i]) / dx * k for a, b in zip(s, s[1:]))
    return {n_: math.degrees(math.atan(v)) for n_, v in (("techo", g(0, 1)), ("panza", g(1, 1)), ("costados", g(2, 0.5)))}


def resistencia(d: dict, v: float = 48 / 3.6) -> dict[str, float]:
    """CD0 del fuselaje referido al ala: fricción turbulenta × factor de forma × imperfecciones, más cola levantada y base."""
    f, k = d["fuselaje"], d["fuselaje"]["forma"]
    n, l = 700, f["longitud_m"]
    xs = [f["x_morro_m"] + l * (i + 0.5) / n for i in range(n)]
    s_moj = sum(perimetro(f, x) for x in xs) * l / n
    a_max = max(area(f, x) for x in xs)
    re = v * l / 1.46e-5
    cf = 0.455 / math.log10(re) ** 2.58
    esb = l / math.sqrt(4 * a_max / math.pi)
    ff = 1 + 60 / esb ** 3 + esb / 400
    eje = [(seccion(f, x)[0] + seccion(f, x)[1]) / 2 for x in (k["x_cola_ancho_m"], f["x_final_m"])]
    u = math.atan((eje[1] - eje[0]) / (f["x_final_m"] - k["x_cola_ancho_m"]))
    base = math.pi / 4 * f["seccion_final_m"] ** 2
    cda = s_moj * cf * ff * k["factor_imperfecciones"] + 3.83 * u ** 2.5 * a_max + 0.15 * base
    return {"mojada_m2": s_moj, "area_max_m2": a_max, "esbeltez": esb, "factor_forma": ff, "cf": cf,
            "cd0": cda / d["ala"]["superficie_m2"]}


def huecos(d: dict) -> dict[str, float]:
    """Holgura mínima [mm] entre cada pieza interior y la cara interior del forro. Negativa = no cabe."""
    f, t = d["fuselaje"], d["tolva"]
    pared = f["forma"]["pared_m"]

    def libre(x, y, z):
        pa = seccion(f, x)[1]
        return min(semiancho(f, x, z) - pared - y, z - pa - pared) * 1000

    c, r = (t["x_ini_m"] + t["x_fin_m"]) / 2, t["diametro_disco_m"] / 2
    zt, tan = t["z_boca_m"], math.tan(math.radians(t["angulo_suelo_deg"]))
    zs = zt - t["altura_m"]
    out = {"tolva": min(libre(x, t["ancho_interior_m"] / 2, z) for x in (t["x_ini_m"], c - r, c, c + r, t["x_fin_m"])
                        for z in (zt, zs + max(0.0, abs(x - c) - r) * tan))}
    z_d = zs - 0.004 - t["espesor_disco_mm"] / 1000
    out["disco"] = min(libre(c + r * math.sin(a), r * math.cos(a), z_d) for a in [i * math.pi / 20 - math.pi / 2 for i in range(21)])
    for n, (x, z, la, an, al) in f["equipos_m"].items():
        out[n] = min(min(libre(x + i * la / 2, an / 2, z + j * al / 2) for i in (-1, 1) for j in (-1, 1)),
                     min((seccion(f, x + i * la / 2)[0] - pared - z - al / 2) * 1000 for i in (-1, 1)))
    return out


def tabla(d: dict) -> str:
    f, r = d["fuselaje"], resistencia(d)
    s = ["  x (mm) | techo | panza | ancho | alto | radio de esquina"]
    for x in f["forma"]["cuadernas_x_m"]:
        te, pa, an, ra = seccion(f, x)
        s.append(f"  {x * 1000:+6.0f} | {te * 1000:+5.0f} | {pa * 1000:+5.0f} | {an * 1000:5.0f} | {(te - pa) * 1000:4.0f} | {ra * 1000:4.0f}")
    s.append("Holguras interiores (mm): " + ", ".join(f"{k} {v:.0f}" for k, v in huecos(d).items()))
    s.append("Cierre hacia la cola: " + ", ".join(f"{k} {v:.1f}°" for k, v in pendientes_deg(f).items()))
    s.append(f"Superficie mojada {r['mojada_m2']:.2f} m², esbeltez {r['esbeltez']:.1f}, factor de forma {r['factor_forma']:.2f}, "
             f"CD0 del fuselaje {r['cd0']:.4f}")
    return "\n".join(s)


if __name__ == "__main__":
    print(tabla(pc.cargar()))
