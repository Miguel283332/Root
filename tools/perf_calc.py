#!/usr/bin/env python3
"""Calculadora de prestaciones del dron reforestador (reproduce las tablas del informe v3).

Los datos salen de hardware/design/parametros.json. Son modelos de primera aproximación
(±25 %): sirven para dimensionar y para detectar errores gordos, no para certificar nada.

    python3 tools/perf_calc.py            # todas las tablas
    python3 tools/perf_calc.py empuje     # 1.1  empuje estático vs. gas
    python3 tools/perf_calc.py crucero    # 1.2/1.3/1.5  pérdida, potencia, autonomía
    python3 tools/perf_calc.py masas      # 1.4/2.2  MTOW y centro de gravedad (y con la batería real)
    python3 tools/perf_calc.py diseno     # cola (volúmenes con la geometría del modelo, V equivalente), diedro, incidencia del ala, golpe de hélice
    python3 tools/perf_calc.py estabilidad  # punto neutro, margen estático, equilibrado, elevador, alerones y timón
    python3 tools/perf_calc.py estructura # flexión del larguero: tensión y flecha a 1 g y a la carga límite
    python3 tools/perf_calc.py configuraciones  # tolva, carga útil, CG y autonomía de las dos configuraciones
    python3 tools/perf_calc.py electrico  # corriente, margen del ESC, fusible y tasa C de la batería
    python3 tools/perf_calc.py suelta 30 12.5   # adelanto de suelta (altura m, velocidad m/s)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARAMS = ROOT / "hardware/design/parametros.json"
KMH = 3.6
IN = 0.0254


def cargar(ruta: Path = PARAMS) -> dict:
    return json.loads(Path(ruta).read_text(encoding="utf-8"))


# ---------------------------------------------------------------- aerodinámica
def peso_n(masa_kg: float, g: float = 9.81) -> float:
    return masa_kg * g


def v_perdida(peso: float, s_m2: float, clmax: float, rho: float = 1.225) -> float:
    """Velocidad de pérdida [m/s]: V_s = sqrt(2W / (rho S CLmax))."""
    return math.sqrt(2 * peso / (rho * s_m2 * clmax))


def cl_vuelo(peso: float, s_m2: float, v: float, rho: float = 1.225) -> float:
    return 2 * peso / (rho * s_m2 * v * v)


def resistencia(peso, s_m2, v, cd0, ar, e, rho=1.225) -> float:
    """Resistencia [N] con polar parabólica CD = CD0 + CL²/(π e AR)."""
    cl = cl_vuelo(peso, s_m2, v, rho)
    cd = cd0 + cl * cl / (math.pi * e * ar)
    return 0.5 * rho * v * v * s_m2 * cd


def potencia_electrica(peso, s_m2, v, cd0, ar, e, eta_helice, eta_motor, rho=1.225) -> float:
    """Potencia eléctrica en crucero nivelado [W]."""
    return resistencia(peso, s_m2, v, cd0, ar, e, rho) * v / (eta_helice * eta_motor)


def autonomia_min(energia_wh: float, p_w: float) -> float:
    return energia_wh / p_w * 60


def alcance_km(v_kmh: float, autonomia_minutos: float) -> float:
    return v_kmh * autonomia_minutos / 60


# ---------------------------------------------------------------- propulsión
def empuje_estatico(p_el_w: float, diametro_m: float, eta=0.8, fm=0.7, rho=1.225) -> float:
    """Empuje estático [N] por teoría del disco: T^1,5 = P·η·FM·sqrt(2ρA)."""
    area = math.pi * (diametro_m / 2) ** 2
    return (p_el_w * eta * fm * math.sqrt(2 * rho * area)) ** (2 / 3)


def v_paso(kv: float, celdas: int, v_celda: float, paso_in: float) -> float:
    """Velocidad teórica de paso [m/s] sin carga: paso × rev/s."""
    return paso_in * IN * kv * celdas * v_celda / 60


def carrera_despegue(masa_kg, v_perdida_ms, empuje_n, mu=0.05, rho=1.225, k=1.2) -> float:
    """Carrera de despegue [m] con aceleración media constante hasta k·V_s."""
    v_lof = k * v_perdida_ms
    a = (empuje_n - mu * peso_n(masa_kg)) / masa_kg
    return v_lof * v_lof / (2 * a)


def adelanto_suelta(altura_m: float, v_ms: float, g: float = 9.81) -> tuple[float, float]:
    """(tiempo de caída [s], distancia recorrida hacia delante [m]) sin viento."""
    t = math.sqrt(2 * altura_m / g)
    return t, v_ms * t


# ---------------------------------------------------------------- masas y CG
def masas_y_cg(comp: list[dict], extra: dict | None = None) -> tuple[float, float]:
    items = list(comp) + ([extra] if extra else [])
    m = sum(c["masa"] for c in items)
    return m, sum(c["masa"] * c["x_m"] for c in items) / m


def desplazamiento_para_cg(comp: list[dict], extra: dict | None, idx: int, x_objetivo: float) -> float:
    """Metros que hay que mover el componente `idx` (+ hacia la cola) para que el CG sea x_objetivo."""
    m, x = masas_y_cg(comp, extra)
    return (x_objetivo - x) * m / comp[idx]["masa"]


# ---------------------------------------------------------------- cola, incidencia, hélice pusher
def coef_volumen_horizontal(sh, lh, s, cuerda):
    return sh * lh / (s * cuerda)


def coef_volumen_vertical(sv, lv, s, envergadura):
    return sv * lv / (s * envergadura)


def cola_v_equivalente(sh: float, sv: float) -> tuple[float, float]:
    """Cola en V (o V invertida) con la misma eficacia que H+V separadas.

    Una superficie de área S inclinada γ respecto a la horizontal aporta S·cos²γ de "horizontal"
    y S·sin²γ de "vertical". Igualando: tan²γ = Sv/Sh y S = Sh + Sv. Devuelve (S total, γ en grados).
    """
    gamma = math.degrees(math.atan(math.sqrt(sv / sh)))
    return sh + sv, gamma


def area_trapecio(cuerda_raiz: float, cuerda_punta: float, altura: float) -> float:
    return (cuerda_raiz + cuerda_punta) / 2 * altura


def centro_aerodinamico_trapecio(x_raiz: float, cuerda_raiz: float, cuerda_punta: float,
                                 altura: float, barrido_ba_deg: float) -> tuple[float, float]:
    """(x del centro aerodinámico, MAC) de una superficie trapezoidal.

    `x_raiz` es el borde de ataque de la raíz y el barrido es el del borde de ataque. El centro
    aerodinámico se toma al 25 % de la cuerda media aerodinámica (MAC).
    """
    lam = cuerda_punta / cuerda_raiz
    mac = 2 / 3 * cuerda_raiz * (1 + lam + lam * lam) / (1 + lam)
    y_mac = altura / 3 * (1 + 2 * lam) / (1 + lam)
    x_le_mac = x_raiz + y_mac * math.tan(math.radians(barrido_ba_deg))
    return x_le_mac + 0.25 * mac, mac


def brazos_cola(d: dict, cg: float) -> tuple[float, float]:
    """(brazo horizontal, brazo vertical) desde el CG hasta el centro aerodinámico de cada cola [m].

    Usa la geometría de parametros.json (`cola.horizontal` y `cola.vertical`, del modelo OpenVSP).
    Si falta, recurre al centroide `cola.x_m` de la tabla de masas (aproximación antigua).
    """
    c = d["cola"]
    if "horizontal" in c and "vertical" in c:
        h, v = c["horizontal"], c["vertical"]
        x_h = h["x_borde_ataque_m"] + 0.25 * h["cuerda_m"]
        x_v, _ = centro_aerodinamico_trapecio(v["x_raiz_borde_ataque_m"], v["cuerda_raiz_m"], v["cuerda_punta_m"],
                                              v["altura_m"], v["barrido_borde_ataque_deg"])
        return x_h - cg, x_v - cg
    return c["x_m"] - cg, c["x_m"] - cg


# ---------------------------------------------------------------- estabilidad longitudinal y mandos
def pendiente_cl_rad(ar: float, e: float = 0.9) -> float:
    """dCL/dα [1/rad] de una superficie de alargamiento `ar`."""
    return pendiente_cl_por_grado(ar, e) * 180 / math.pi


def gradiente_downwash(cl_alfa_ala_rad: float, ar_ala: float) -> float:
    """dε/dα de la estela del ala en la cola (aproximación elíptica): 2·CLα/(π·AR)."""
    return 2 * cl_alfa_ala_rad / (math.pi * ar_ala)


def punto_neutro_mac(a_ala: float, a_cola: float, st_s: float, brazo_cola_mac: float, de_da: float) -> float:
    """Punto neutro (ala + cola) como fracción de la MAC desde el borde de ataque.

    El centro aerodinámico del ala está al 25 % de la MAC; `brazo_cola_mac` es la distancia del centro
    aerodinámico del ala al de la cola en MAC. Sin efecto del fuselaje (ver `d_np_fuselaje_mac`).
    """
    k = a_cola * (1 - de_da) * st_s
    return 0.25 + k * brazo_cola_mac / (a_ala + k)


def d_np_fuselaje_mac(w_fuselaje_m: float, l_fuselaje_m: float, s_m2: float, mac_m: float,
                      cl_alfa_ala_por_grado: float, k_f: float = 0.37) -> float:
    """Desplazamiento del punto neutro por el fuselaje [MAC] (Multhopp; negativo = hacia el morro).

    dCm/dα = K_f·w²·l / (36,5·S·MAC) por grado; `k_f` ≈ 0,37 sale de integrar Multhopp con la planta del fuselaje
    y el ala a un tercio de la longitud. (Antes se usaba 0,03, diez veces menos: era de otra fórmula.)
    """
    return -(k_f * w_fuselaje_m ** 2 * l_fuselaje_m / (36.5 * s_m2 * mac_m)) / cl_alfa_ala_por_grado


def cl_cola_equilibrio(cm_ac: float, cl_ala: float, x_cg_mac: float, v_h: float) -> float:
    """CL de la cola para equilibrar el avión (negativo = la cola empuja hacia abajo)."""
    return (cm_ac + cl_ala * (x_cg_mac - 0.25)) / v_h


def eficacia_superficie(cuerda_rel: float, factor_viscoso: float = 0.8) -> float:
    """Eficacia τ de una superficie de mando de `cuerda_rel` de la cuerda (Glauert, con factor viscoso/hueco)."""
    theta = math.acos(2 * cuerda_rel - 1)
    return factor_viscoso * (1 - (theta - math.sin(theta)) / math.pi)


def cl_delta_aleron(cl_alfa_rad: float, tau: float, cuerda: float, s: float, b: float, y1: float, y2: float) -> float:
    """Cl_δa [1/rad] de dos alerones de cuerda constante entre y1 e y2 (por semiala), deflexión antisimétrica."""
    return cl_alfa_rad * tau * cuerda * (y2 ** 2 - y1 ** 2) / (s * b)


def cl_p_rectangular(cl_alfa_rad: float) -> float:
    """Amortiguamiento en alabeo Cl_p de un ala rectangular: −CLα/6."""
    return -cl_alfa_rad / 6


def velocidad_alabeo_deg_s(cl_da: float, delta_deg: float, cl_p: float, v: float, b: float) -> float:
    """Velocidad de alabeo estacionaria [°/s] con deflexión media `delta_deg` (sin diedro ni guiñada)."""
    p = -cl_da * math.radians(delta_deg) / cl_p * 2 * v / b
    return math.degrees(p)


def cn_delta_timon(a_v: float, tau: float, v_v: float) -> float:
    """Cn_δr [1/rad] del timón de dirección (sin efecto del fuselaje)."""
    return a_v * tau * v_v


def fuerza_cola_n(v: float, s_h: float, a_cola: float, tau: float, delta_deg: float, rho: float = 1.225) -> float:
    """Fuerza de la cola horizontal [N] al deflectar el elevador `delta_deg`."""
    return 0.5 * rho * v * v * s_h * a_cola * tau * math.radians(delta_deg)


def fuerza_cola_rotacion_n(peso: float, x_cg: float, x_ruedas: float, x_cola: float) -> float:
    """Fuerza de la cola para levantar el morro cuando el CG está delante de las ruedas principales (contando la sustentación del ala)."""
    return max(peso * (x_ruedas - x_cg) / (x_cola - x_ruedas), 0.0)


# ---------------------------------------------------------------- diedro
def cl_beta_diedro(cl_alfa_por_grado: float, diedro_deg: float) -> float:
    """Derivada del momento de alabeo con el derrape debida al diedro [1/rad] (negativa = estabiliza).

    Teoría de línea sustentadora para un ala rectangular recta: Cl_beta = -CLalfa·Gamma/4, con
    CLalfa en 1/rad y Gamma el diedro de cada semiala. Orientativa (±30 %); no incluye fuselaje ni ala alta/baja.
    """
    return -cl_alfa_por_grado * 180 / math.pi * math.radians(diedro_deg) / 4


def factor_sustentacion_diedro(diedro_deg: float) -> float:
    """Pérdida de pendiente de sustentación (y de CLmax vertical) por el diedro: cos²(Gamma)."""
    return math.cos(math.radians(diedro_deg)) ** 2


def aumento_resistencia_inducida_diedro(diedro_deg: float) -> float:
    """Aumento relativo de la resistencia inducida: la envergadura proyectada baja con cos(Gamma)."""
    return 1 / factor_sustentacion_diedro(diedro_deg) - 1


def pendiente_cl_vertical_por_rad(altura: float, area: float, e: float = 0.9) -> float:
    """dCL/dbeta [1/rad] del timón vertical sin efectos de fuselaje ni de la cola horizontal."""
    ar = altura * altura / area
    a0 = 2 * math.pi
    return a0 / (1 + a0 / (math.pi * e * ar))


def cn_beta_vertical(a_v: float, sv: float, lv: float, s: float, b: float) -> float:
    """Estabilidad direccional del timón vertical [1/rad]: Cn_beta = a_v · V_V (sin efecto del fuselaje)."""
    return a_v * coef_volumen_vertical(sv, lv, s, b)


def pendiente_cl_por_grado(ar: float, e: float = 0.9) -> float:
    """dCL/dα [1/°] de un ala finita (corrección de Prandtl sobre a0 = 2π/rad)."""
    a0 = 2 * math.pi * math.pi / 180
    return a0 / (1 + a0 * 57.2958 / (math.pi * e * ar))


def incidencia_necesaria_deg(cl: float, alpha0_deg: float, ar: float, e: float = 0.9) -> float:
    """Ángulo de ataque del perfil (respecto a su cuerda) para dar `cl`."""
    return cl / pendiente_cl_por_grado(ar, e) + alpha0_deg


def holgura_helice_suelo_m(pata_m: float, radio_rueda_m: float, radio_helice_m: float,
                           ala_sobre_eje_m: float = 0.0, elevacion_motor_m: float = 0.0,
                           espesor_inferior_ala_m: float = 0.009) -> float:
    """Distancia de la punta inferior de la hélice al suelo con el avión nivelado [m].

    Todo se mide desde el eje del botalón (positivo hacia arriba). El suelo queda a
    `pata + radio_rueda + espesor_inferior_ala - ala_sobre_eje` por debajo del eje y la punta de la
    hélice a `radio_helice - elevacion_motor`. Negativo = la hélice estaría bajo el suelo.
    """
    prof_suelo = -ala_sobre_eje_m + espesor_inferior_ala_m + pata_m + radio_rueda_m
    prof_punta = radio_helice_m - elevacion_motor_m
    return prof_suelo - prof_punta


def pata_necesaria_m(holgura_objetivo_m: float, radio_rueda_m: float, radio_helice_m: float,
                     ala_sobre_eje_m: float = 0.0, elevacion_motor_m: float = 0.0,
                     espesor_inferior_ala_m: float = 0.009) -> float:
    """Longitud de pata principal para lograr `holgura_objetivo_m` entre la hélice y el suelo."""
    return (holgura_objetivo_m + radio_helice_m - elevacion_motor_m
            + ala_sobre_eje_m - espesor_inferior_ala_m - radio_rueda_m)


def profundidad_suelo_m(pata_m: float, radio_rueda_m: float, ala_sobre_eje_m: float = 0.0,
                        espesor_inferior_ala_m: float = 0.009) -> float:
    """Profundidad del suelo bajo el eje del botalón con el avión nivelado [m]."""
    return -ala_sobre_eje_m + espesor_inferior_ala_m + pata_m + radio_rueda_m


def pata_morro_nivelada_m(prof_suelo_m: float, fuselaje_bajo_eje_m: float, radio_rueda_morro_m: float) -> float:
    """Longitud de la pata de morro para que el avión quede nivelado sobre las tres ruedas [m].

    `fuselaje_bajo_eje_m` es lo que baja el fuselaje por debajo del eje del botalón en el punto de anclaje.
    """
    return prof_suelo_m - fuselaje_bajo_eje_m - radio_rueda_morro_m


def aumento_cd0_patas(longitud_extra_m: float, ancho_frontal_m: float, n_patas: int, s_m2: float,
                      cd_pata: float = 1.0) -> float:
    """Aumento de CD0 por alargar `n_patas` patas fijas `longitud_extra_m` (sección de `ancho_frontal_m`)."""
    return n_patas * cd_pata * ancho_frontal_m * longitud_extra_m / s_m2


def profundidad_aleta_ventral_m(radio_helice_m: float, x_ruedas_m: float, x_helice_m: float, x_aleta_m: float,
                                cabeceo_deg: float, elevacion_motor_m: float = 0.0) -> float:
    """Cuánto debe bajar la aleta ventral bajo el eje del botalón para tocar el suelo antes que la hélice.

    El avión pivota sobre las ruedas principales: un punto a distancia L detrás de ellas desciende en
    proporción a L·tan(cabeceo), y la hélice, más atrás que la aleta, desciende más. Resultado:
    d = (radio_helice - elevacion_motor) + (L_helice - L_aleta)·tan(cabeceo).
    """
    return (radio_helice_m - elevacion_motor_m
            + ((x_helice_m - x_ruedas_m) - (x_aleta_m - x_ruedas_m)) * math.tan(math.radians(cabeceo_deg)))


def cabeceo_max_sin_golpe_deg(holgura_m: float, brazo_m: float) -> float:
    """Cabeceo del avión al que la punta baja de la hélice pusher toca el suelo (pivota sobre las ruedas)."""
    return math.degrees(math.atan(holgura_m / brazo_m))


def holgura_necesaria_m(cabeceo_deg: float, brazo_m: float) -> float:
    return brazo_m * math.tan(math.radians(cabeceo_deg))


def tabla_diseno(d: dict) -> str:
    a, c, t = d["ala"], d["cola"], d["tren"]
    cg = masas_y_cg(d["masas_kg"]["componentes"], d["masas_kg"]["carga_util"])[1]
    lh, lv = brazos_cola(d, cg)
    vh = coef_volumen_horizontal(c["horizontal_m2"], lh, a["superficie_m2"], a["cuerda_m"])
    vv = coef_volumen_vertical(c["vertical_m2"], lv, a["superficie_m2"], a["envergadura_m"])
    s_v, g = cola_v_equivalente(c["horizontal_m2"], c["vertical_m2"])
    w = peso_n(d["mision"]["masa_calculo_prestaciones_kg"], d["atmosfera"]["g_m_s2"])
    vs = v_perdida(w, a["superficie_m2"], a["clmax"])
    cl_cru = cl_vuelo(w, a["superficie_m2"], 45 / KMH)
    cl_lof = cl_vuelo(w, a["superficie_m2"], 1.2 * vs)
    brazo = t["x_plano_helice_m"] - t["x_principales_m"]
    gam = a.get("diedro_semiala_deg", 0.0)
    cl_alfa = a.get("cl_alfa_vlm_por_grado", pendiente_cl_por_grado(a["alargamiento"]))
    clb = cl_beta_diedro(cl_alfa, gam)
    ver = c.get("vertical")
    cnb = None
    if ver:
        a_v = pendiente_cl_vertical_por_rad(ver["altura_m"], c["vertical_m2"])
        cnb = cn_beta_vertical(a_v, c["vertical_m2"], lv, a["superficie_m2"], a["envergadura_m"])
    s = [f"COLA (brazo desde el CG al centro aerodinámico: horizontal {lh:.2f} m, vertical {lv:.2f} m)",
         f"  coef. de volumen horizontal V_H = {vh:.2f}  (rango habitual 0,3-0,6)",
         f"  coef. de volumen vertical   V_V = {vv:.3f} (rango habitual 0,02-0,05)",
         f"  cola en V equivalente: {s_v:.2f} m² totales a {g:.0f}° de la horizontal "
         f"(H+V actuales: {c['horizontal_m2'] + c['vertical_m2']:.2f} m²) -> no ahorra superficie",
         "ALA",
         f"  dCL/dα = {pendiente_cl_por_grado(a['alargamiento']):.3f} por grado (AR {a['alargamiento']})",
         f"  CL a 45 km/h = {cl_cru:.2f} -> ángulo de ataque del perfil {incidencia_necesaria_deg(cl_cru, a['alpha0_deg'], a['alargamiento']):.1f}° "
         f"(= incidencia del ala si el fuselaje va nivelado)",
         f"  CL al despegar (1,2·Vs) = {cl_lof:.2f} -> {incidencia_necesaria_deg(cl_lof, a['alpha0_deg'], a['alargamiento']):.1f}°",
         f"DIEDRO ({gam:g}° por semiala)",
         f"  Cl_beta = {clb:+.3f} por rad (CLalfa {cl_alfa:.4f}/°; negativo = estable en alabeo)",
         f"  pérdida de sustentación vertical: {1 - factor_sustentacion_diedro(gam):.2%}; "
         f"resistencia inducida +{aumento_resistencia_inducida_diedro(gam):.2%}"]
    if cnb:
        s.append(f"  Cn_beta del timón vertical = {cnb:+.3f} por rad -> Cl_beta/Cn_beta = {abs(clb) / cnb:.2f} "
                 "(orientativo: demasiado diedro frente al timón favorece el balanceo holandés; demasiado poco, la espiral)")
    r_h = d["propulsion"]["helice_diametro_in"] * IN / 2
    hol = t["eje_a_suelo_m"] - r_h
    s += ["TREN Y HÉLICE",
          f"  holgura de la hélice: {hol * 1000:.0f} mm; toca el suelo a {cabeceo_max_sin_golpe_deg(hol, brazo):.1f}° de cabeceo "
          f"(despegue limitado a {t['cabeceo_despegue_max_deg']}°)",
          f"  vuelco hacia atrás en parado: {vuelco_atras_deg(t['x_principales_m'], cg, t['eje_a_suelo_m']):.1f}° (CG supuesto en el eje del botalón)",
          f"  carga en la rueda de morro: {(t['x_principales_m'] - cg) / (t['x_principales_m'] - t['x_morro_m']):.0%} del peso"]
    return "\n".join(s)


def tabla_estabilidad(d: dict) -> str:
    a, c, mn, f = d["ala"], d["cola"], d["mandos"], d["fuselaje"]
    rho, g = d["atmosfera"]["rho_kg_m3"], d["atmosfera"]["g_m_s2"]
    cg = masas_y_cg(d["masas_kg"]["componentes"], d["masas_kg"]["carga_util"])[1]
    mac, s, b = a["cuerda_m"], a["superficie_m2"], a["envergadura_m"]
    h, v = c["horizontal"], c["vertical"]
    w = peso_n(d["mision"]["masa_calculo_prestaciones_kg"], g)
    lh, lv = brazos_cola(d, cg)
    x_ac_h = h["x_borde_ataque_m"] + 0.25 * h["cuerda_m"]
    ar_h = h["envergadura_m"] / h["cuerda_m"]
    ar_v = v["altura_m"] ** 2 / c["vertical_m2"]
    a_w, a_h, a_v = pendiente_cl_rad(a["alargamiento"]), pendiente_cl_rad(ar_h), pendiente_cl_rad(ar_v)
    de_da = gradiente_downwash(a_w, a["alargamiento"])
    x_np = punto_neutro_mac(a_w, a_h, c["horizontal_m2"] / s, (x_ac_h - 0.25 * mac) / mac, de_da)
    d_f = d_np_fuselaje_mac(f["seccion_max_ancho_m"], f["longitud_m"], s, mac, pendiente_cl_por_grado(a["alargamiento"]))
    x_cg = cg / mac
    lo, hi = d["masas_kg"]["objetivo_cg_frac_mac"]
    # equilibrado en crucero con el fuselaje nivelado
    cl_cru = pendiente_cl_por_grado(a["alargamiento"]) * (a["incidencia_deg"] - a["alpha0_deg"])
    v_nivel = math.sqrt(2 * w / (rho * s * cl_cru))
    v_h = coef_volumen_horizontal(c["horizontal_m2"], lh, s, mac)
    cl_t = cl_cola_equilibrio(a["cm_ac"], cl_cru, x_cg, v_h)
    eps = math.degrees(de_da * cl_cru / a_w)
    alfa_t_nec = math.degrees(cl_t / a_h)
    alfa_t = -eps + mn["incidencia_cola_deg"]
    tau_e = eficacia_superficie(mn["elevador"]["cuerda_rel"])
    d_elev = (alfa_t_nec - alfa_t) / tau_e
    # alabeo
    al = mn["aleron"]
    tau_a = eficacia_superficie(al["cuerda_rel"])
    cl_da = cl_delta_aleron(a_w, tau_a, mac, s, b, al["y_interior_m"], al["y_exterior_m"])
    cl_p = cl_p_rectangular(a_w)
    d_med = (al["recorrido_arriba_deg"] + al["recorrido_abajo_deg"]) / 2
    # guiñada
    tau_r = eficacia_superficie(1 - mn["timon"]["cuerda_rel_bisagra"])
    cn_dr = cn_delta_timon(a_v, tau_r, coef_volumen_vertical(c["vertical_m2"], lv, s, b))
    # rotación en el despegue (TKOFF_ROTATE_SPD = 12 m/s)
    f_disp = (fuerza_cola_n(12.0, c["horizontal_m2"], a_h, tau_e, mn["elevador"]["recorrido_deg"], rho)
              * mn["elevador"]["envergadura_m"] / h["envergadura_m"])      # el elevador deja un hueco central para el cono de cola
    f_nec = fuerza_cola_rotacion_con_ala_n(d, w, cg, 12.0)
    return "\n".join([
        f"ESTABILIDAD LONGITUDINAL (CLα ala {a_w:.2f}/rad, cola {a_h:.2f}/rad, dε/dα {de_da:.2f})",
        f"  punto neutro ala + cola: {x_np:.1%} MAC; fuselaje (Multhopp, K_f 0,37): {d_f:+.1%} MAC",
        f"  CG {x_cg:.1%} MAC -> margen estático {x_np + d_f - x_cg:.1%} MAC; con el CG en {lo:.0%}: {x_np + d_f - lo:.1%}; "
        f"en {hi:.0%}: {x_np + d_f - hi:.1%}",
        f"  CG trasero con margen del 5 %: {x_np + d_f - 0.05:.1%} MAC",
        f"EQUILIBRADO EN CRUCERO (incidencia {a['incidencia_deg']:g}°, cola {mn['incidencia_cola_deg']:g}°)",
        f"  el fuselaje va nivelado a {v_nivel * KMH:.1f} km/h (CL {cl_cru:.2f})",
        f"  cola: CL {cl_t:+.2f} (empuja hacia abajo), ángulo de ataque {alfa_t_nec:+.1f}° necesario frente a {alfa_t:+.1f}° "
        f"con incidencia de cola {mn['incidencia_cola_deg']:g}° -> elevador de equilibrado {d_elev:+.1f}° (negativo = borde de salida arriba)",
        f"ELEVADOR ({mn['elevador']['cuerda_rel']:.0%} de la cuerda, τ {tau_e:.2f})",
        f"  fuerza de la cola a 12 m/s con {mn['elevador']['recorrido_deg']}°: {f_disp:.1f} N frente a {f_nec:.1f} N necesarios "
        f"para levantar el morro (margen x{f_disp / f_nec:.1f}, contando la sustentación del ala)",
        f"ALERONES ({al['cuerda_rel']:.0%} de la cuerda, de y = {al['y_interior_m']} a {al['y_exterior_m']} m, τ {tau_a:.2f}; "
        f"recorrido {al['recorrido_arriba_deg']}° arriba / {al['recorrido_abajo_deg']}° abajo)",
        f"  Cl_δa = {cl_da:.3f} /rad, Cl_p = {cl_p:+.2f}; velocidad de alabeo con {d_med:g}° medios: "
        f"{velocidad_alabeo_deg_s(cl_da, d_med, cl_p, 12.5, b):.0f}°/s a 12,5 m/s y "
        f"{velocidad_alabeo_deg_s(cl_da, d_med, cl_p, 13.9, b):.0f}°/s a 50 km/h (sin el freno del diedro)",
        f"TIMÓN ({1 - mn['timon']['cuerda_rel_bisagra']:.0%} de la cuerda, τ {tau_r:.2f}): Cn_δr = {cn_dr:.3f} /rad"])


# ---------------------------------------------------------------- eléctrico
def tubo_inercia_mm4(od_mm: float, id_mm: float) -> float:
    return math.pi * (od_mm ** 4 - id_mm ** 4) / 64


def momento_raiz_nm(masa_kg: float, masa_ala_kg: float, envergadura_m: float, n: float, g: float = 9.81) -> float:
    """Momento flector en la raíz con carga uniforme en la envergadura y factor de carga n.

    El peso del ala viaja con ella y la alivia: solo cuenta (masa total - masa del ala).
    """
    q = n * (masa_kg - masa_ala_kg) * g / envergadura_m
    return q * (envergadura_m / 2) ** 2 / 2


def tension_tubo_mpa(momento_nm: float, od_mm: float, id_mm: float) -> float:
    return momento_nm * 1000 * (od_mm / 2) / tubo_inercia_mm4(od_mm, id_mm)


def flecha_punta_m(momento_raiz: float, semienvergadura_m: float, e_gpa: float, od_mm: float, id_mm: float) -> float:
    """Flecha de una ménsula con carga uniforme: q·L⁴/(8EI), escrita con M = q·L²/2 (despreciando el foam)."""
    return momento_raiz * semienvergadura_m ** 2 / (4 * e_gpa * 1e9 * tubo_inercia_mm4(od_mm, id_mm) * 1e-12)


def par_de_tubos_inercia_mm4(od_mm: float, id_mm: float, separacion_mm: float) -> float:
    """Dos tubos iguales, uno sobre otro, unidos por un alma rígida a cortante (Steiner)."""
    area = math.pi / 4 * (od_mm ** 2 - id_mm ** 2)
    return 2 * (tubo_inercia_mm4(od_mm, id_mm) + area * (separacion_mm / 2) ** 2)


def momento_ala_nm(m_raiz: float, y: float, semi: float) -> float:
    """Momento a la distancia y del centro, con carga uniforme."""
    return m_raiz * (1 - y / semi) ** 2


def estructura_ala(d: dict, n: float, masa_kg: float | None = None) -> dict:
    """Tensiones [MPa] y flecha [m] del larguero de tres tramos (docs/rediseno-tubos.md) a n g.

    Hipótesis: carga uniforme (más severa que la real), foam solo donde no hay tubo, uniones pegadas sin deslizamiento.
    """
    a, l = d["ala"], d["larguero"]
    comp = d["masas_kg"]["componentes"]
    m = masa_kg or masas_y_cg(comp, d["masas_kg"]["carga_util"])[0]
    m_ala = next(c["masa"] for c in comp if c["nombre"] == "Ala")
    semi, od, di, e = a["envergadura_m"] / 2, l["od_mm"], l["id_mm"], l["modulo_e_gpa"]
    c, x, v, r = l["central"], l["exterior"], l["vaina"], l["varilla_interior"]
    m0 = momento_raiz_nm(m, m_ala, 2 * semi, n)
    i_t, i_c = tubo_inercia_mm4(od, di), par_de_tubos_inercia_mm4(od, di, c["separacion_centros_mm"])
    i_r = i_t + tubo_inercia_mm4(r["diametro_mm"], 0) * r["modulo_e_gpa"] / e      # inercia equivalente en carbono
    y_j = c["semilongitud_m"]
    m_j, m_r = momento_ala_nm(m0, y_j, semi), momento_ala_nm(m0, r["y_fin_m"], semi)

    def ei(y):                                                                    # N·m²
        i = i_c if y < y_j else i_r if y < r["y_fin_m"] else i_t
        return e * i / 1000 if y < x["y_fin_m"] else l["foam_ei_nm2"]

    pasos = 3000
    dy = semi / pasos
    flecha = sum(momento_ala_nm(m0, (k + 0.5) * dy, semi) / ei((k + 0.5) * dy) * (semi - (k + 0.5) * dy) * dy
                 for k in range(pasos))
    f_cost = m_j / v["separacion_costillas_m"]
    q = 2 * m0 / semi                                                             # cortante en la raíz [N]
    area = math.pi / 4 * (od ** 2 - di ** 2)
    flujo = max(q, f_cost) * area * c["separacion_centros_mm"] / 2 / i_c           # flujo de cortante del alma [N/mm]
    return {"m_raiz": m0, "m_union": m_j, "central": m0 * 1000 * (c["separacion_centros_mm"] + od) / 2 / i_c,
            "vaina": tension_tubo_mpa(m_j, v["od_mm"], v["id_mm"]), "exterior": m_j * 1000 * od / 2 / i_r,
            "exterior_sin_varilla": max(tension_tubo_mpa(m_j, od, di), 0.0), "fin_varilla": tension_tubo_mpa(m_r, od, di),
            "costillas_n": f_cost, "alma": flujo / c["alma_mm"][0], "flecha": flecha}


def ensayo_tubo(d: dict) -> tuple[float, float]:
    """(tensión [MPa], flecha en el centro [mm]) del tubo 12/10 solo en el ensayo de flexión en tres puntos."""
    l, g = d["larguero"], d["atmosfera"]["g_m_s2"]
    p, luz = l["ensayo_tubo"]["masa_kg"] * g, l["ensayo_tubo"]["luz_m"]
    i = tubo_inercia_mm4(l["od_mm"], l["id_mm"])
    return tension_tubo_mpa(p * luz / 4, l["od_mm"], l["id_mm"]), p * (luz * 1000) ** 3 / (48 * l["modulo_e_gpa"] * 1000 * i)


def tabla_estructura(d: dict) -> str:
    l = d["larguero"]
    n, adm = l["factor_carga_limite"], l["tension_admisible_mpa"]
    e1, en = estructura_ala(d, 1), estructura_ala(d, n)
    fila = lambda t, k: f"  {t}: {en[k]:.0f} MPa, reserva {adm / en[k]:.2f}"          # noqa: E731
    return "\n".join([
        f"Momento en el centro: {e1['m_raiz']:.1f} N·m a 1 g; {en['m_raiz']:.0f} N·m a {n:g} g. En la unión (y = 0,50 m): {en['m_union']:.0f} N·m a {n:g} g",
        f"TENSIONES A {n:g} g (admisible SUPUESTA {adm} MPa; se pide reserva >= 1,5)",
        fila("tramo central, dos tubos 12/10 superpuestos", "central"),
        fila("vaina 16/14 en la unión", "vaina"),
        fila("tubo exterior 12/10 con varilla de fibra de vidrio", "exterior"),
        fila("tubo exterior donde acaba la varilla", "fin_varilla"),
        fila("(sin varilla sería)", "exterior_sin_varilla"),
        f"  alma de contrachapado: {en['alma']:.1f} MPa a cortante; cada costilla de la unión recibe {en['costillas_n']:.0f} N",
        f"FLECHA DE PUNTA: {e1['flecha'] * 1000:.0f} mm a 1 g; {en['flecha'] * 1000:.0f} mm a {n:g} g",
        "ENSAYO DE CADA TUBO: {:.1f} kg en el centro de {:.2f} m -> {:.0f} MPa y {:.0f} mm de flecha si E es el supuesto".format(
            l["ensayo_tubo"]["masa_kg"], l["ensayo_tubo"]["luz_m"], *ensayo_tubo(d)),
        "No incluye pandeo local, fatiga ni fallos de pegado: hace falta la prueba de carga antes de volar."])


# ---------------------------------------------------------------- tolva y tren
def capacidad_tolva(d: dict) -> tuple[float, int]:
    """(volumen útil [L], bolas que caben). El suelo sube con pendiente desde el disco hacia los dos extremos."""
    t = d["tolva"]
    largo = t["x_fin_m"] - t["x_ini_m"]
    ala = (largo - t["diametro_disco_m"]) / 2
    v = t["ancho_interior_m"] * (largo * t["altura_m"] - ala * ala * math.tan(math.radians(t["angulo_suelo_deg"])))
    v_bola = math.pi / 6 * (d["mision"]["diametro_bola_mm"] / 1000) ** 3
    return v * 1000, int(v * t["empaquetado"] / v_bola)


def vuelco_atras_deg(x_ruedas: float, x_cg: float, altura_cg: float) -> float:
    """Cabeceo a partir del cual el avión parado cae sobre la cola."""
    return math.degrees(math.atan((x_ruedas - x_cg) / altura_cg))


def fuerza_cola_rotacion_con_ala_n(d: dict, peso: float, x_cg: float, v: float) -> float:
    """Fuerza hacia abajo en la cola para levantar el morro a v [m/s], con la sustentación y el Cm del ala (fuselaje nivelado)."""
    a, t, h = d["ala"], d["tren"], d["cola"]["horizontal"]
    q_s = 0.5 * d["atmosfera"]["rho_kg_m3"] * v * v * a["superficie_m2"]
    cl = pendiente_cl_por_grado(a["alargamiento"]) * (a["incidencia_deg"] - a["alpha0_deg"])
    m = (peso * (t["x_principales_m"] - x_cg) - q_s * cl * (t["x_principales_m"] - 0.25 * a["cuerda_m"])
         - a["cm_ac"] * q_s * a["cuerda_m"])
    return m / (h["x_borde_ataque_m"] + 0.25 * h["cuerda_m"] - t["x_principales_m"])


def energia_util_wh(d: dict, capacidad_ah: float | None = None) -> float:
    b = d["bateria"]
    v = b.get("v_nominal_celda", d["propulsion"]["v_nominal_celda"])
    return (capacidad_ah or b["capacidad_ah"]) * d["propulsion"]["celdas"] * v * b["energia_util_frac"]


def configuraciones(d: dict) -> list[dict]:
    """Las dos formas de cargar el avión: siembra (más bolas) y larga distancia (un pack más)."""
    a, p, b, k = d["ala"], d["propulsion"], d["bateria"], d["masas_kg"]
    x = b["pack_extra"]
    pack = {"nombre": "pack extra", "masa": x["masa_kg"], "x_m": x["x_m"]}
    casos = [("Siembra", k["componentes"], k["carga_util"]["masa"], b["capacidad_ah"]),
             ("Larga distancia", k["componentes"] + [pack], x["bolas"] * d["mision"]["masa_bola_g"] / 1000,
              b["capacidad_ah"] + x["capacidad_ah"])]
    out = []
    for nombre, comp, carga, ah in casos:
        m0, x0 = masas_y_cg(comp)
        m1, x1 = masas_y_cg(comp, {"masa": carga, "x_m": k["carga_util"]["x_m"]})
        e_wh, w = energia_util_wh(d, ah), peso_n(m1)
        c = {"nombre": nombre, "carga": carga, "vacio": m0, "mtow": m1, "cg_vacio": x0 / a["cuerda_m"], "cg": x1 / a["cuerda_m"],
             "wh": e_wh, "vs": v_perdida(w, a["superficie_m2"], a["clmax_3d_estimado"]) * KMH}
        for v in (45, 48, 50):
            pw = potencia_electrica(w, a["superficie_m2"], v / KMH, a["cd0"], a["alargamiento"], a["e_oswald"],
                                    p["eficiencia_helice"], p["eficiencia_motor_esc"])
            c[f"min_{v}"] = autonomia_min(e_wh, pw)
        out.append(c)
    return out


def tabla_configuraciones(d: dict) -> str:
    v, n = capacidad_tolva(d)
    s = [f"Tolva: {v:.1f} L útiles, unas {n} bolas de {d['mision']['diametro_bola_mm']} mm"]
    for c in configuraciones(d):
        s.append(f"{c['nombre']}: carga {c['carga']:.1f} kg, vacío {c['vacio']:.2f} kg, despegue {c['mtow']:.2f} kg, "
                 f"CG {c['cg_vacio']:.1%} -> {c['cg']:.1%} MAC, {c['wh']:.0f} Wh útiles, pérdida {c['vs']:.1f} km/h, "
                 f"autonomía {c['min_45']:.0f} / {c['min_48']:.0f} / {c['min_50']:.0f} min a 45 / 48 / 50 km/h")
    return "\n".join(s)


def corriente_a(p_w: float, v: float) -> float:
    return p_w / v


def tabla_electrico(d: dict) -> str:
    p, b = d["propulsion"], d["bateria"]
    v = p["celdas"] * b["v_nominal_celda"]
    v_min = p["celdas"] * b["v_min_celda"]            # umbral de failsafe de batería baja
    i_max = corriente_a(p["potencia_max_w"], v)
    i_max_baja = corriente_a(p["potencia_max_w"], v_min)
    w = peso_n(d["mision"]["masa_calculo_prestaciones_kg"], d["atmosfera"]["g_m_s2"])
    a, rho = d["ala"], d["atmosfera"]["rho_kg_m3"]
    s = [f"Batería {p['celdas']}S: {v:.1f} V nominal, {b['capacidad_ah']:g} Ah ({v * b['capacidad_ah']:.0f} Wh)",
         f"Motor: {p['motor']} — {p['motor_tipo']}",
         f"ESC: {p['esc_tipo']}",
         f"Corriente a gas pleno ({p['potencia_max_w']} W): {i_max:.0f} A a {v:.1f} V; "
         f"{i_max_baja:.0f} A si la batería cae a {v_min:.1f} V ({b['v_min_celda']:g} V/celda)",
         f"  límite del motor: {p['corriente_max_a']} A -> {i_max_baja / p['corriente_max_a']:.0%} del límite en el peor caso",
         f"  margen del ESC ({p['esc_corriente_continua_a']} A): x{p['esc_corriente_continua_a'] / i_max:.2f} "
         f"({p['esc_corriente_continua_a'] / i_max_baja:.2f} con la batería baja; se recomienda >= 1,25)",
         f"  tasa C pedida a la batería: {i_max / b['capacidad_ah']:.1f} C continuos "
         f"-> exigir >= {b['tasa_c_continua_min']} C (margen x{b['tasa_c_continua_min'] / (i_max / b['capacidad_ah']):.1f})",
         f"  fusible de potencia: {p['fusible_a']} A de acción lenta (40 A del informe saltaría: {i_max:.0f} A > 40 A)",
         f"  conector {p['conector_potencia']}",
         "Corriente en crucero:"]
    for vk in (45, 50, 60):
        pw = potencia_electrica(w, a["superficie_m2"], vk / KMH, a["cd0"], a["alargamiento"], a["e_oswald"],
                                p["eficiencia_helice"], p["eficiencia_motor_esc"], rho)
        s.append(f"  {vk} km/h: {pw:.0f} W -> {corriente_a(pw, v):.1f} A")
    return "\n".join(s)


# ---------------------------------------------------------------- informes
def tabla_empuje(d: dict) -> str:
    p, g = d["propulsion"], d["atmosfera"]["g_m_s2"]
    diam = p["helice_diametro_in"] * IN
    w = peso_n(d["mision"]["masa_calculo_prestaciones_kg"], g)
    filas = [("30 %", 150), ("50 %", 400), ("75 %", 800), ("100 %", p["potencia_max_w"])]
    s = ["Acelerador | P eléctrica | Empuje estático | Empuje/peso (MTOW %.1f kg)" %
         d["mision"]["masa_calculo_prestaciones_kg"]]
    for nom, pw in filas:
        t = empuje_estatico(pw, diam, p["eficiencia_motor_esc"], p["figura_merito"], d["atmosfera"]["rho_kg_m3"])
        s.append(f"{nom:>10} | {pw:>6} W    | {t / g:5.2f} kg       | {t / w:4.2f}")
    s.append(f"Corriente al 100 %: {p['potencia_max_w'] / (p['celdas'] * p['v_nominal_celda']):.0f} A "
             f"(límite del motor {p['corriente_max_a']} A)")
    return "\n".join(s)


def tabla_crucero(d: dict) -> str:
    a, p, b, rho = d["ala"], d["propulsion"], d["bateria"], d["atmosfera"]["rho_kg_m3"]
    w = peso_n(d["mision"]["masa_calculo_prestaciones_kg"], d["atmosfera"]["g_m_s2"])
    vs = v_perdida(w, a["superficie_m2"], a["clmax"], rho)
    vs_f = v_perdida(w, a["superficie_m2"], a["clmax_con_flaps"], rho)
    e_wh = energia_util_wh(d)
    vp = v_paso(p["kv"], p["celdas"], p["v_nominal_celda"], p["helice_paso_in"])
    s = [f"Pérdida: {vs * KMH:.1f} km/h (CLmax {a['clmax']}), {vs_f * KMH:.1f} km/h con flaps "
         f"(CLmax {a['clmax_con_flaps']}) — el diseño actual no lleva flaps",
         f"Velocidad de paso de la hélice: {vp * KMH:.0f} km/h sin carga",
         f"Energía útil: {e_wh:.0f} Wh",
         "V crucero | V/Vs | CL    | P eléctrica | Autonomía | Alcance"]
    for vk in (40, 45, 50, 60):
        v = vk / KMH
        pw = potencia_electrica(w, a["superficie_m2"], v, a["cd0"], a["alargamiento"], a["e_oswald"],
                                p["eficiencia_helice"], p["eficiencia_motor_esc"], rho)
        mins = autonomia_min(e_wh, pw)
        s.append(f"{vk:>5} km/h | {v / vs:4.2f} | {cl_vuelo(w, a['superficie_m2'], v, rho):4.2f} | "
                 f"{pw:6.0f} W    | {mins:5.0f} min | {alcance_km(vk, mins):4.0f} km")
    t_est = empuje_estatico(p["potencia_max_w"], p["helice_diametro_in"] * IN, p["eficiencia_motor_esc"],
                            p["figura_merito"], rho)
    m = d["mision"]["mtow_diseno_kg"]
    s.append(f"Carrera de despegue (MTOW {m} kg, empuje medio 0,6·estático): "
             f"{carrera_despegue(m, vs, 0.6 * t_est):.0f} m")
    return "\n".join(s)


def tabla_masas(d: dict) -> str:
    comp, carga = d["masas_kg"]["componentes"], d["masas_kg"]["carga_util"]
    m0, x0 = masas_y_cg(comp)
    m1, x1 = masas_y_cg(comp, carga)
    cuerda = d["ala"]["cuerda_m"]
    lo, hi = d["masas_kg"]["objetivo_cg_frac_mac"]
    s = ["Componente                                   masa kg    x m    momento"]
    for c in comp:
        s.append(f"{c['nombre']:<44} {c['masa']:5.2f}  {c['x_m']:+6.2f}  {c['masa'] * c['x_m']:+7.3f}")
    s.append(f"Vacío:   {m0:5.2f} kg  CG = {x0 * 1000:+5.0f} mm  ({x0 / cuerda:5.1%} MAC)")
    s.append(f"Cargado: {m1:5.2f} kg  CG = {x1 * 1000:+5.0f} mm  ({x1 / cuerda:5.1%} MAC)")
    ok = lo <= x1 / cuerda <= hi
    s.append(f"Objetivo {lo:.0%}-{hi:.0%} MAC: {'OK' if ok else 'FUERA'}; "
             f"MTOW de diseño {d['mision']['mtow_diseno_kg']} kg, máximo {d['mision']['mtow_max_kg']} kg")
    return "\n".join(s)


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    d = cargar()
    cmd = argv[0] if argv else "todo"
    if cmd == "suelta":
        h, v = float(argv[1]), float(argv[2])
        t, x = adelanto_suelta(h, v)
        print(f"Altura {h:g} m, velocidad {v:g} m/s ({v * KMH:.0f} km/h): caída {t:.2f} s, "
              f"adelanto {x:.1f} m (sin viento)")
        return 0
    tablas = {"empuje": tabla_empuje, "crucero": tabla_crucero, "masas": tabla_masas, "electrico": tabla_electrico,
              "diseno": tabla_diseno, "estabilidad": tabla_estabilidad, "estructura": tabla_estructura,
              "configuraciones": tabla_configuraciones}
    if cmd == "todo":
        for n, f in tablas.items():
            print(f"=== {n} ===\n{f(d)}\n")
    elif cmd in tablas:
        print(tablas[cmd](d))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
