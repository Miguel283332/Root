#!/usr/bin/env python3
"""Dibuja el plano acotado del diseño vigente (docs/img/plano-rediseno.svg) desde hardware/design/parametros.json.

    python3 tools/plano.py
"""
from __future__ import annotations

import math

import perf_calc as pc

SALIDA = pc.ROOT / "docs/img/plano-rediseno.svg"
PERFIL = pc.ROOT / "docs/construccion/datos/clarky_selig.dat"
TUBO, VAINA, FOAM, ALMA, TOLVA, BAT = "#1f2937", "#b45309", "#e8eef5", "#d6a354", "#86b98a", "#7da2d6"


class Vista:
    """Pasa de metros a píxeles; v crece hacia arriba (o hacia abajo con signo=1)."""

    def __init__(self, x0, y0, escala, signo=-1):
        self.x0, self.y0, self.e, self.s, self.out = x0, y0, escala, signo, []

    def p(self, x, y):
        return self.x0 + x * self.e, self.y0 + self.s * y * self.e

    def poli(self, pts, fill="none", stroke="#334155", w=1.2, cerrado=True, extra=""):
        q = " ".join(f"{a:.1f},{b:.1f}" for a, b in (self.p(*t) for t in pts))
        self.out.append(f'<{"polygon" if cerrado else "polyline"} points="{q}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" {extra}/>')

    def caja(self, x1, y1, x2, y2, **k):
        self.poli([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], **k)

    def linea(self, x1, y1, x2, y2, stroke="#334155", w=1.2, extra=""):
        self.poli([(x1, y1), (x2, y2)], stroke=stroke, w=w, cerrado=False, extra=extra)

    def circulo(self, x, y, r, fill="none", stroke="#334155", w=1.2):
        a, b = self.p(x, y)
        self.out.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{r * self.e:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>')

    def texto(self, x, y, t, ancla="middle", tam=13, dx=0, dy=0, color="#0f172a", peso="400"):
        a, b = self.p(x, y)
        self.out.append(f'<text x="{a + dx:.1f}" y="{b + dy:.1f}" text-anchor="{ancla}" font-size="{tam}" fill="{color}" font-weight="{peso}">{t}</text>')

    def cota(self, x1, x2, y, t):
        self.linea(x1, y, x2, y, stroke="#64748b", w=1, extra='marker-start="url(#f)" marker-end="url(#f)"')
        self.texto((x1 + x2) / 2, y, t, dy=-5, tam=12, color="#475569")


def mm(x):
    return f"{x * 1000:.0f}"


def perfil():
    pts = []
    for linea in PERFIL.read_text().splitlines():
        try:
            x, z = map(float, linea.split())
        except ValueError:
            continue
        pts.append((x, z))
    return pts


def lateral(d):
    v = Vista(400, 250, 660)
    f, t, h, ver, to = d["fuselaje"], d["tren"], d["cola"]["horizontal"], d["cola"]["vertical"], d["tolva"]
    te, pa, fin = f["z_techo_m"], f["z_panza_m"], f["x_final_m"]
    v.texto(-0.45, 0.42, "Vista lateral", "start", 17, peso="600")
    techo = [(-0.45, 0.0), (-0.42, 0.028), (-0.35, 0.047), (-0.12, te), (0.28, te), (fin, 0.02)]
    panza = [(fin, -0.02), (0.28, pa), (-0.12, pa), (-0.35, -0.06), (-0.42, -0.03)]
    x0, ta = ver["x_raiz_borde_ataque_m"], math.tan(math.radians(ver["barrido_borde_ataque_deg"]))
    v.poli([(x0, 0.045), (x0 + ver["altura_m"] * ta, ver["altura_m"]), (x0 + ver["altura_m"] * ta + ver["cuerda_punta_m"], ver["altura_m"]),
            (x0 + ver["cuerda_raiz_m"], 0.02)], fill=FOAM)
    v.poli(techo + panza, fill="#f8fafc", w=1.6)
    v.linea(*[f["x_botalon_m"][0], 0], *[f["x_botalon_m"][1], 0], stroke=VAINA, w=6)
    v.texto(0.52, 0, "botalón 16/14 × 620", tam=11, dy=-7, color=VAINA)
    zt = te - 0.005
    za = zt - to["altura_m"]
    c = (to["x_ini_m"] + to["x_fin_m"]) / 2
    r = to["diametro_disco_m"] / 2
    sube = (c - r - to["x_ini_m"]) * math.tan(math.radians(to["angulo_suelo_deg"]))
    v.poli([(to["x_ini_m"], zt), (to["x_fin_m"], zt), (to["x_fin_m"], za + sube), (c + r, za), (c - r, za), (to["x_ini_m"], za + sube)], fill=TOLVA, w=1)
    v.texto(c, 0.0, "tolva", tam=13)
    v.caja(c - r, za - 0.036, c + r, za - 0.006, fill="#4d8b57", w=1)
    v.texto(c, za - 0.021, "disco de 6 celdas", tam=10, dy=4, color="#fff")
    b = d["masas_kg"]["componentes"][0]["x_m"]
    v.caja(b - 0.07, -0.05, b + 0.07, -0.005, fill=BAT, w=1)
    v.texto(b, -0.028, "batería", tam=12, dy=4)
    v.caja(-0.35, 0.0, -0.21, 0.03, fill="#c9b7e0", w=1)
    v.texto(-0.28, 0.015, "electrónica", tam=11, dy=4)
    i = math.radians(d["ala"]["incidencia_deg"])
    v.poli([(0.3 * (x * math.cos(i) + z * math.sin(i)), te + 0.017 + 0.3 * (z * math.cos(i) - x * math.sin(i))) for x, z in perfil()], fill=FOAM, w=1.6)
    v.caja(h["x_borde_ataque_m"], -0.004, h["x_borde_ataque_m"] + h["cuerda_m"], 0.004, fill=FOAM)
    s, rp, rm = -t["eje_a_suelo_m"], t["radio_rueda_principal_m"], t["radio_rueda_morro_m"]
    v.linea(t["x_principales_m"], pa, t["x_principales_m"], s + rp, w=3)
    v.circulo(t["x_principales_m"], s + rp, rp, fill="#cbd5e1")
    v.linea(t["x_morro_m"], -0.04, t["x_morro_m"], s + rm, w=2.5)
    v.circulo(t["x_morro_m"], s + rm, rm, fill="#cbd5e1")
    rh = d["propulsion"]["helice_diametro_in"] * pc.IN / 2
    v.linea(t["x_plano_helice_m"], -rh, t["x_plano_helice_m"], rh, stroke="#dc2626", w=4)
    v.linea(-0.5, s, 1.05, s, stroke="#94a3b8", w=2)
    v.texto(t["x_plano_helice_m"], s, f"{(-s - rh) * 1000:.0f} mm", "start", 12, dx=8, dy=-28, color="#dc2626")
    v.texto(t["x_plano_helice_m"], rh, "hélice 18\"", tam=12, dy=-8, color="#dc2626")
    m = d["masas_kg"]
    cg = pc.masas_y_cg(m["componentes"], m["carga_util"])[1]
    v.circulo(cg, 0.135, 0.007, fill="#dc2626", stroke="#dc2626")
    v.texto(cg, 0.135, f"CG a {mm(cg)} mm del borde de ataque", "start", 12, dx=10, dy=4)
    v.cota(-0.45, fin, s - 0.072, "1400 mm")
    v.cota(t["x_morro_m"], t["x_principales_m"], s - 0.035, "550 mm")
    return v.out


def planta(d):
    v = Vista(100, 630, 700, 1)
    a, l, al = d["ala"], d["larguero"], d["mandos"]["aleron"]
    b, c = a["envergadura_m"] / 2, a["cuerda_m"]
    ce, ex, va, vr = l["central"], l["exterior"], l["vaina"], l["varilla_interior"]
    yj = ce["semilongitud_m"]
    v.texto(0, -0.11, "Semiala en planta (la otra es simétrica)", "start", 17, peso="600")
    v.caja(0, 0, yj, c, fill="#dbe6f2")
    v.caja(yj, 0, b, c, fill=FOAM)
    v.caja(al["y_interior_m"], c * (1 - al["cuerda_rel"]), al["y_exterior_m"], c, fill="#fff")
    v.texto((al["y_interior_m"] + al["y_exterior_m"]) / 2, c * 0.875, "alerón 670 × 75", tam=12, dy=4)
    xc, xe = ce["x_cuerda_mm"] / 1000, ex["x_cuerda_mm"] / 1000
    v.linea(0, xc, yj, xc, stroke=TUBO, w=8)
    v.linea(va["y_inicio_m"], xe + 0.006, va["y_fin_m"], xe + 0.006, stroke=VAINA, w=12)
    v.linea(ex["y_inicio_m"], xe + 0.006, ex["y_fin_m"], xe + 0.006, stroke=TUBO, w=6)
    v.linea(vr["y_inicio_m"], xe + 0.006, vr["y_fin_m"], xe + 0.006, stroke=ALMA, w=2.5)
    v.texto(0.02, xc, "2 tubos 12/10, uno sobre otro", "start", 12, dy=-9)
    v.texto(va["y_inicio_m"], xe, "vaina 16/14 × 180", tam=12, dx=60, dy=28, color=VAINA)
    v.texto(1.0, xe, "1 tubo 12/10 entero", tam=12, dy=-6)
    v.texto(0.62, xe, "varilla de abedul dentro", tam=12, dy=28, color="#92620f")
    v.linea(yj, -0.02, yj, c + 0.02, stroke="#dc2626", w=1.5, extra='stroke-dasharray="6 4"')
    v.cota(0, yj, -0.035, f"panel central, {mm(yj)} (plano)")
    v.cota(yj, b, -0.035, f"panel exterior desmontable, 1000 (diedro {a['diedro_panel_exterior_deg']:g}°)".replace(".", ","))
    v.cota(ex["y_inicio_m"], ex["y_fin_m"], c + 0.045, "tubo exterior, 1000")
    return v.out


def seccion(d, x0, titulo, union):
    v = Vista(x0, 1025, 1500)
    l = d["larguero"]
    v.texto(0, 0.065, titulo, "start", 15, peso="600")
    v.poli([(0.3 * x, 0.3 * z) for x, z in perfil()], fill=FOAM, w=1.6)
    xc, z = l["central"]["x_cuerda_mm"] / 1000, 0.0095
    s = l["central"]["separacion_centros_mm"] / 2000
    v.caja(xc - 0.004, z - 0.005, xc + 0.004, z + 0.005, fill=ALMA, w=0.8)
    for zz in (z - s, z + s):
        v.circulo(xc, zz, 0.006, fill=TUBO)
        v.circulo(xc, zz, 0.005, fill="#fff")
    if union:
        xe = l["exterior"]["x_cuerda_mm"] / 1000 + 0.006
        v.circulo(xe, 0.011, 0.008, fill=VAINA)
        v.circulo(xe, 0.011, 0.007, fill="#fff")
        v.circulo(xe, 0.011, 0.006, fill=TUBO)
        v.circulo(xe, 0.011, 0.005, fill=ALMA)
        v.texto(xe, 0.011, "vaina, tubo y varilla", "start", 12, dx=18, dy=4)
    else:
        v.texto(xc, z, "alma de contrachapado 8 × 8", "start", 12, dx=16, dy=4)
        v.texto(xc, z - s, "centros a 20 mm", "end", 12, dx=-16, dy=0)
    return v.out


def main():
    d = pc.cargar()
    cuerpo = lateral(d) + planta(d) + seccion(d, 100, "Sección en el centro", False) + seccion(d, 660, "Sección en la unión (y = 0,41 m)", True)
    SALIDA.parent.mkdir(exist_ok=True)
    SALIDA.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -60 1240 1140" font-family="Helvetica, Arial, sans-serif">'
        '<defs><marker id="f" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        '<path d="M0 0L8 4L0 8z" fill="#64748b"/></marker></defs><rect y="-60" width="1240" height="1140" fill="#fff"/>\n'
        + "\n".join(cuerpo) + "\n</svg>\n", encoding="utf-8")
    print(f"escrito {SALIDA}")


if __name__ == "__main__":
    main()
