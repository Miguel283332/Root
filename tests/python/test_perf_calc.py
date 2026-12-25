"""Las calculadoras deben reproducir las tablas del informe técnico v3 (tolerancia: modelo ±25 %,
aquí exigimos acuerdo con las cifras redondeadas del informe, <= 5 %)."""
import json
import math
import unittest

import _ruta  # noqa: F401
import perf_calc as pc

D = pc.cargar()
KMH = 3.6


def cerca(test, valor, esperado, tol=0.05):
    test.assertLessEqual(abs(valor - esperado) / esperado, tol, f"{valor} vs {esperado}")


class PruebasPrestaciones(unittest.TestCase):
    def setUp(self):
        self.w = pc.peso_n(D["mision"]["masa_calculo_prestaciones_kg"])
        self.a = D["ala"]
        self.p = D["propulsion"]

    def test_velocidad_de_perdida(self):          # informe 1.5: ~36 km/h y ~32 km/h con flaps
        cerca(self, pc.v_perdida(self.w, self.a["superficie_m2"], self.a["clmax"]) * KMH, 36)
        cerca(self, pc.v_perdida(self.w, self.a["superficie_m2"], self.a["clmax_con_flaps"]) * KMH, 32, 0.03)

    def test_cl_a_45_kmh(self):                   # informe 1.5: CL ~ 0,77
        cerca(self, pc.cl_vuelo(self.w, self.a["superficie_m2"], 45 / KMH), 0.77, 0.03)

    def test_potencia_y_autonomia(self):          # informe 1.3
        e_wh = D["bateria"]["capacidad_ah"] * 6 * 3.7 * D["bateria"]["energia_util_frac"]
        cerca(self, e_wh, 178, 0.01)
        for vk, p_inf, min_inf in ((45, 120, 89), (50, 140, 76), (60, 200, 54)):
            pw = pc.potencia_electrica(self.w, self.a["superficie_m2"], vk / KMH, self.a["cd0"],
                                       self.a["alargamiento"], self.a["e_oswald"],
                                       self.p["eficiencia_helice"], self.p["eficiencia_motor_esc"])
            cerca(self, pw, p_inf)
            cerca(self, pc.autonomia_min(e_wh, pw), min_inf)

    def test_empuje_estatico(self):               # informe 1.1
        diam = self.p["helice_diametro_in"] * pc.IN
        for pw, kg in ((150, 1.5), (400, 2.8), (800, 4.4), (1200, 5.8)):
            t = pc.empuje_estatico(pw, diam, self.p["eficiencia_motor_esc"], self.p["figura_merito"])
            cerca(self, t / 9.81, kg, 0.05)

    def test_velocidad_de_paso(self):             # informe 1.2: ~74 km/h
        cerca(self, pc.v_paso(400, 6, 3.7, 5.5) * KMH, 74, 0.02)

    def test_carrera_de_despegue(self):           # informe 1.5: 10-20 m
        vs = pc.v_perdida(pc.peso_n(7.1), self.a["superficie_m2"], self.a["clmax"])
        t_est = pc.empuje_estatico(1200, 18 * pc.IN, 0.8, 0.7)
        self.assertTrue(10 <= pc.carrera_despegue(7.1, vs, 0.6 * t_est) <= 20)

    def test_adelanto_de_suelta(self):            # informe 3.4: ~2,5 s y ~31 m a 30 m y 45 km/h
        t, x = pc.adelanto_suelta(30, 12.5)
        cerca(self, t, 2.5, 0.03)
        cerca(self, x, 31, 0.03)

    def test_masas_y_cg(self):                    # informe 2.2
        comp = D["masas_kg"]["componentes"]
        m0, x0 = pc.masas_y_cg(comp)
        self.assertAlmostEqual(m0, 4.62, places=2)
        self.assertAlmostEqual(x0, 0.080, places=3)
        m1, x1 = pc.masas_y_cg(comp, D["masas_kg"]["carga_util"])
        self.assertAlmostEqual(m1, 7.12, places=2)
        self.assertAlmostEqual(x1, 0.080, places=3)
        lo, hi = D["masas_kg"]["objetivo_cg_frac_mac"]
        self.assertTrue(lo <= x1 / D["ala"]["cuerda_m"] <= hi)
        self.assertLessEqual(m1, D["mision"]["mtow_max_kg"])

    def test_vaciar_la_tolva_no_mueve_el_cg(self):   # idea clave del informe 2.2
        comp = D["masas_kg"]["componentes"]
        _, x_vacio = pc.masas_y_cg(comp)
        _, x_lleno = pc.masas_y_cg(comp, D["masas_kg"]["carga_util"])
        self.assertAlmostEqual(x_vacio, x_lleno, places=3)

    def test_corriente_a_gas_pleno_supera_un_fusible_de_40_a(self):
        # Hallazgo documentado en docs/discrepancias-y-pendientes.md
        amperios = D["propulsion"]["potencia_max_w"] / (6 * 3.7)
        self.assertGreater(amperios, 40)
        self.assertTrue(math.isclose(amperios, 54, abs_tol=1))

    def test_dimensionado_electrico(self):
        v = self.p["celdas"] * self.p["v_nominal_celda"]
        i_max = pc.corriente_a(self.p["potencia_max_w"], v)
        # el ESC de 80 A deja >= 25 % de margen incluso con la batería en el umbral de failsafe (3,5 V/celda)
        i_baja = pc.corriente_a(self.p["potencia_max_w"], self.p["celdas"] * 3.5)
        self.assertGreaterEqual(self.p["esc_corriente_continua_a"] / i_baja, 1.25)
        # el fusible debe cubrir la corriente máxima con holgura y no superar la capacidad del ESC
        self.assertGreater(self.p["fusible_a"], 1.25 * i_max)
        self.assertLessEqual(self.p["fusible_a"], self.p["esc_corriente_continua_a"])
        # la batería debe poder entregarla con margen
        c_pedida = i_max / D["bateria"]["capacidad_ah"]
        self.assertGreaterEqual(D["bateria"]["tasa_c_continua_min"], 1.5 * c_pedida)
        # el peor caso queda por debajo del límite del motor
        self.assertLess(i_baja, self.p["corriente_max_a"])
        self.assertIn("brushless", self.p["motor_tipo"])
        self.assertIn("brushless", self.p["esc_tipo"])

    def test_bateria_de_la_ficha_adelanta_el_cg_y_se_corrige_moviendola(self):
        comp = [dict(c) for c in D["masas_kg"]["componentes"]]
        comp[0]["masa"] = D["bateria"]["masa_ficha_kg"]
        carga = D["masas_kg"]["carga_util"]
        m_v, x_v = pc.masas_y_cg(comp)
        m_c, x_c = pc.masas_y_cg(comp, carga)
        self.assertAlmostEqual(m_c, 7.22, places=2)
        self.assertLess(x_v / D["ala"]["cuerda_m"], D["masas_kg"]["objetivo_cg_frac_mac"][0])  # 24,8 % < 25 %
        self.assertLessEqual(m_c, D["mision"]["mtow_max_kg"])
        dx = pc.desplazamiento_para_cg(comp, carga, 0, 0.080)
        self.assertAlmostEqual(dx * 1000, 17, delta=1)
        comp[0]["x_m"] += dx
        _, x_nuevo = pc.masas_y_cg(comp, carga)
        self.assertAlmostEqual(x_nuevo, 0.080, places=4)

    def test_cola_convencional_dentro_de_rangos_habituales(self):
        c, a = D["cola"], D["ala"]
        cg = pc.masas_y_cg(D["masas_kg"]["componentes"], D["masas_kg"]["carga_util"])[1]
        lh, lv = pc.brazos_cola(D, cg)       # centro aerodinámico de cada cola al CG (geometría del modelo OpenVSP)
        self.assertTrue(0.3 <= pc.coef_volumen_horizontal(c["horizontal_m2"], lh, a["superficie_m2"], a["cuerda_m"]) <= 0.6)
        self.assertTrue(0.02 <= pc.coef_volumen_vertical(c["vertical_m2"], lv, a["superficie_m2"], a["envergadura_m"]) <= 0.05)

    def test_geometria_de_cola_coincide_con_el_modelo(self):
        # Medido en el STL del modelo OpenVSP (docs/construccion/9.2c-modelo-openvsp.md)
        c = D["cola"]
        h, v = c["horizontal"], c["vertical"]
        self.assertAlmostEqual(h["envergadura_m"] * h["cuerda_m"], c["horizontal_m2"], places=3)
        s_v = pc.area_trapecio(v["cuerda_raiz_m"], v["cuerda_punta_m"], v["altura_m"])
        self.assertAlmostEqual(s_v, c["vertical_m2"], delta=0.005)
        lh, lv = pc.brazos_cola(D, 0.080)
        self.assertAlmostEqual(lh, 0.550, delta=0.005)   # 0,55 + 0,25·0,32 - 0,08
        self.assertAlmostEqual(lv, 0.534, delta=0.005)   # centro aerodinámico del trapecio al CG
        # el borde de salida de la punta del vertical no pasa del final del fuselaje
        x_te_punta = (v["x_raiz_borde_ataque_m"]
                      + v["altura_m"] * pc.math.tan(pc.math.radians(v["barrido_borde_ataque_deg"]))
                      + v["cuerda_punta_m"])
        self.assertAlmostEqual(x_te_punta, 0.923, delta=0.005)
        self.assertLess(x_te_punta, D["fuselaje"]["x_final_m"])

    def test_fuselaje_coherente_con_la_guia(self):
        f = D["fuselaje"]
        self.assertAlmostEqual(f["x_final_m"] - f["x_morro_m"], f["longitud_m"], places=6)
        self.assertAlmostEqual(f["longitud_m"], 0.9 + f["botalon_longitud_m"], places=6)   # caja 900 mm + botalón 500 mm
        self.assertEqual(f["x_morro_m"], D["tren"]["x_morro_m"])

    def test_centro_aerodinamico_de_un_rectangulo(self):
        x_ac, mac = pc.centro_aerodinamico_trapecio(0.55, 0.32, 0.32, 0.6, 0.0)
        self.assertAlmostEqual(mac, 0.32, places=9)
        self.assertAlmostEqual(x_ac, 0.55 + 0.25 * 0.32, places=9)

    def test_diedro_decidido_y_su_coste(self):
        # Decisión: 3° por semiala (docs/decisiones-de-diseno.md §5)
        a = D["ala"]
        g = a["diedro_semiala_deg"]
        self.assertEqual(g, 3.0)
        clb = pc.cl_beta_diedro(a["cl_alfa_vlm_por_grado"], g)
        self.assertAlmostEqual(clb, -0.063, delta=0.002)
        self.assertLess(clb, -0.05)          # al menos ~0,05 por rad de estabilidad de alabeo
        # el coste aerodinámico es despreciable: < 0,3 % de pérdida de sustentación y de resistencia inducida
        self.assertLess(1 - pc.factor_sustentacion_diedro(g), 0.003)
        self.assertLess(pc.aumento_resistencia_inducida_diedro(g), 0.003)
        # y con la misma autonomía a 45 km/h (menos de 0,3 min de diferencia de ~87)
        w = pc.peso_n(D["mision"]["masa_calculo_prestaciones_kg"])
        p = self.p
        e_wh = D["bateria"]["capacidad_ah"] * 6 * 3.7 * D["bateria"]["energia_util_frac"]
        def minutos(e):
            return pc.autonomia_min(e_wh, pc.potencia_electrica(w, a["superficie_m2"], 45 / KMH, a["cd0"],
                                                                 a["alargamiento"], e, p["eficiencia_helice"],
                                                                 p["eficiencia_motor_esc"]))
        e0 = a["e_oswald"]
        self.assertLess(minutos(e0) - minutos(e0 * pc.factor_sustentacion_diedro(g)), 0.3)

    def test_relacion_cl_beta_cn_beta(self):
        c, a = D["cola"], D["ala"]
        cg = pc.masas_y_cg(D["masas_kg"]["componentes"], D["masas_kg"]["carga_util"])[1]
        _, lv = pc.brazos_cola(D, cg)
        a_v = pc.pendiente_cl_vertical_por_rad(c["vertical"]["altura_m"], c["vertical_m2"])
        cnb = pc.cn_beta_vertical(a_v, c["vertical_m2"], lv, a["superficie_m2"], a["envergadura_m"])
        self.assertAlmostEqual(cnb, 0.060, delta=0.004)
        clb = pc.cl_beta_diedro(a["cl_alfa_vlm_por_grado"], a["diedro_semiala_deg"])
        self.assertTrue(0.8 <= abs(clb) / cnb <= 1.3)    # ni sobra diedro frente al timón ni falta

    def test_cola_en_v_equivalente_no_ahorra_superficie(self):
        s_v, gamma = pc.cola_v_equivalente(0.19, 0.15)
        self.assertAlmostEqual(s_v, 0.34, places=6)
        self.assertAlmostEqual(gamma, 41.6, delta=0.3)
        # comprobación: la V reparte su área en horizontal efectiva y vertical efectiva
        g = math.radians(gamma)
        self.assertAlmostEqual(s_v * math.cos(g) ** 2, 0.19, places=3)
        self.assertAlmostEqual(s_v * math.sin(g) ** 2, 0.15, places=3)

    def test_incidencia_del_ala(self):
        a = D["ala"]
        cl = pc.cl_vuelo(pc.peso_n(6.9), a["superficie_m2"], 45 / KMH)
        # α₀ = -3,65° (XFoil real): CL 0,79 a 45 km/h pide ≈ 5,1° de ángulo de ataque del perfil (con el α₀ del informe, -4,5°, eran 4,3°)
        self.assertAlmostEqual(pc.incidencia_necesaria_deg(cl, a["alpha0_deg"], a["alargamiento"]), 5.1, delta=0.3)
        self.assertAlmostEqual(a["alpha0_deg"], -3.65, delta=0.1)
        self.assertAlmostEqual(pc.pendiente_cl_por_grado(10), 0.090, delta=0.005)

    def test_helice_pusher_golpea_el_suelo_con_la_holgura_del_informe(self):
        brazo = D["tren"]["x_helice_m"] - D["tren"]["x_principales_m"]
        self.assertAlmostEqual(pc.cabeceo_max_sin_golpe_deg(0.050, brazo), 3.7, delta=0.1)
        self.assertGreater(pc.holgura_necesaria_m(15, brazo), 0.2)
        # ida y vuelta
        h = pc.holgura_necesaria_m(6, brazo)
        self.assertAlmostEqual(pc.cabeceo_max_sin_golpe_deg(h, brazo), 6, places=6)

    def test_holgura_de_la_helice_con_la_geometria_del_modelo(self):
        # Pata de 180 mm, rueda Ø85 mm, ala sobre el eje del botalón y hélice de 18": casi sin holgura
        t = D["tren"]
        r_h = D["propulsion"]["helice_diametro_in"] * pc.IN / 2
        kw = dict(radio_rueda_m=t["radio_rueda_principal_m"], radio_helice_m=r_h,
                  ala_sobre_eje_m=t["ala_sobre_eje_botalon_m"], elevacion_motor_m=t["elevacion_motor_m"])
        hol = pc.holgura_helice_suelo_m(t["pata_principal_guia_m"], **kw)
        self.assertAlmostEqual(hol * 1000, 3, delta=2)
        self.assertLess(hol, 0.050)                      # con la pata de la guía, lejos del objetivo de >= 70-100 mm
        # decisión (opción A): patas de 280 mm dan >= 100 mm
        self.assertGreaterEqual(pc.holgura_helice_suelo_m(t["pata_principal_m"], **kw), 0.100)
        self.assertGreater(pc.cabeceo_max_sin_golpe_deg(0.100, t["x_helice_m"] - t["x_principales_m"]), 5)   # > límite de ArduPilot
        # la pata necesaria da exactamente la holgura pedida (ida y vuelta)
        for objetivo in (0.070, 0.100):
            pata = pc.pata_necesaria_m(objetivo, **kw)
            self.assertAlmostEqual(pc.holgura_helice_suelo_m(pata, **kw), objetivo, places=9)
        self.assertAlmostEqual(pc.pata_necesaria_m(0.100, **kw) * 1000, 277, delta=2)

    def test_elevar_el_motor_o_el_ala_cambia_la_holgura_en_la_misma_cantidad(self):
        base = dict(pata_m=0.18, radio_rueda_m=0.0425, radio_helice_m=0.2286)
        h0 = pc.holgura_helice_suelo_m(**base)
        self.assertAlmostEqual(pc.holgura_helice_suelo_m(**base, elevacion_motor_m=0.05) - h0, 0.05, places=9)
        self.assertAlmostEqual(pc.holgura_helice_suelo_m(**base, ala_sobre_eje_m=-0.06) - h0, 0.06, places=9)

    def test_aleta_ventral_de_100_mm_no_protege_la_helice(self):
        t = D["tren"]
        r_h = D["propulsion"]["helice_diametro_in"] * pc.IN / 2
        d = pc.profundidad_aleta_ventral_m(r_h, t["x_principales_m"], t["x_plano_helice_m"], t["x_aleta_ventral_m"], 5)
        self.assertAlmostEqual(d * 1000, 243, delta=3)
        self.assertGreater(d, 0.108)                     # la de la guía (100 mm bajo un botalón de Ø16 mm) queda corta
        # con el motor elevado la aleta necesaria se acorta
        self.assertLess(pc.profundidad_aleta_ventral_m(r_h, t["x_principales_m"], t["x_plano_helice_m"],
                                                       t["x_aleta_ventral_m"], 5, 0.10), d - 0.09)

    def test_pata_de_morro_para_quedar_nivelado(self):
        t = D["tren"]
        prof = pc.profundidad_suelo_m(t["pata_principal_m"], t["radio_rueda_principal_m"], t["ala_sobre_eje_botalon_m"])
        morro = pc.pata_morro_nivelada_m(prof, t["morro_bajo_fuselaje_m"], t["radio_rueda_morro_m"])
        self.assertAlmostEqual(morro * 1000, 254, delta=3)
        self.assertGreater(morro, t["pata_morro_guia_m"])      # la guía (200 mm) se queda corta con patas de 280 mm

    def test_coste_de_alargar_las_patas_es_pequeno_pero_no_nulo(self):
        a, p, b = D["ala"], D["propulsion"], D["bateria"]
        w = pc.peso_n(D["mision"]["masa_calculo_prestaciones_kg"])
        e_wh = b["capacidad_ah"] * 6 * 3.7 * b["energia_util_frac"]

        def minutos(cd0):
            return pc.autonomia_min(e_wh, pc.potencia_electrica(w, a["superficie_m2"], 45 / KMH, cd0, a["alargamiento"],
                                                                 a["e_oswald"], p["eficiencia_helice"], p["eficiencia_motor_esc"]))
        extra = D["tren"]["pata_principal_m"] - D["tren"]["pata_principal_guia_m"]
        d4 = pc.aumento_cd0_patas(extra, 0.004, 2, a["superficie_m2"])
        self.assertAlmostEqual(d4, 0.0009, delta=0.0001)
        perdida = minutos(a["cd0"]) - minutos(a["cd0"] + d4)
        self.assertTrue(0.5 < perdida < 3)                       # ~1,4 min de ~87 con patas de 4 mm de canto

    def _estabilidad(self):
        a, c = D["ala"], D["cola"]
        cg = pc.masas_y_cg(D["masas_kg"]["componentes"], D["masas_kg"]["carga_util"])[1]
        h = c["horizontal"]
        a_w = pc.pendiente_cl_rad(a["alargamiento"])
        a_h = pc.pendiente_cl_rad(h["envergadura_m"] / h["cuerda_m"])
        de_da = pc.gradiente_downwash(a_w, a["alargamiento"])
        x_ac_h = h["x_borde_ataque_m"] + 0.25 * h["cuerda_m"]
        x_np = pc.punto_neutro_mac(a_w, a_h, c["horizontal_m2"] / a["superficie_m2"],
                                   (x_ac_h - 0.25 * a["cuerda_m"]) / a["cuerda_m"], de_da)
        return cg, a_w, a_h, x_np

    def test_margen_estatico_en_el_rango_del_cg(self):
        cg, _, _, x_np = self._estabilidad()
        lo, hi = D["masas_kg"]["objetivo_cg_frac_mac"]
        self.assertAlmostEqual(x_np, 0.387, delta=0.01)
        for x in (lo, cg / D["ala"]["cuerda_m"], hi):
            self.assertGreater(x_np - x, 0.07)          # margen estático >= 7 % MAC en todo el rango objetivo
        # el fuselaje, muy fino frente al ala, apenas mueve el punto neutro
        f = D["fuselaje"]
        d_f = pc.d_np_fuselaje_mac(f["seccion_max_ancho_m"], f["longitud_m"], D["ala"]["superficie_m2"],
                                   D["ala"]["cuerda_m"], pc.pendiente_cl_por_grado(D["ala"]["alargamiento"]))
        self.assertTrue(-0.01 < d_f < 0)

    def test_incidencia_de_4_grados_nivela_el_fuselaje_en_crucero(self):
        a = D["ala"]
        cl = pc.pendiente_cl_por_grado(a["alargamiento"]) * (a["incidencia_deg"] - a["alpha0_deg"])
        v = math.sqrt(2 * pc.peso_n(D["mision"]["masa_calculo_prestaciones_kg"]) / (1.225 * a["superficie_m2"] * cl)) * KMH
        self.assertTrue(44 <= v <= 50)                  # dentro del crucero de 45-50 km/h

    def test_equilibrado_y_elevador(self):
        cg, a_w, a_h, _ = self._estabilidad()
        a, c = D["ala"], D["cola"]
        lh, _ = pc.brazos_cola(D, cg)
        v_h = pc.coef_volumen_horizontal(c["horizontal_m2"], lh, a["superficie_m2"], a["cuerda_m"])
        cl = pc.pendiente_cl_por_grado(a["alargamiento"]) * (a["incidencia_deg"] - a["alpha0_deg"])
        cl_t = pc.cl_cola_equilibrio(a["cm_ac"], cl, cg / a["cuerda_m"], v_h)
        self.assertTrue(-0.25 < cl_t < -0.10)           # la cola empuja hacia abajo: Cm del Clark Y negativo
        tau_e = pc.eficacia_superficie(D["mandos"]["elevador"]["cuerda_rel"])
        self.assertAlmostEqual(tau_e, 0.54, delta=0.03)
        # elevador con margen para rotar a 12 m/s (TKOFF_ROTATE_SPD)
        w = pc.peso_n(D["mision"]["masa_calculo_prestaciones_kg"])
        disp = (pc.fuerza_cola_n(12.0, c["horizontal_m2"], a_h, tau_e, D["mandos"]["elevador"]["recorrido_deg"])
                * D["mandos"]["elevador"]["envergadura_m"] / c["horizontal"]["envergadura_m"])   # hueco central del cono
        self.assertAlmostEqual(D["mandos"]["elevador"]["envergadura_m"] + D["mandos"]["elevador"]["hueco_central_m"] + 0.02,
                               c["horizontal"]["envergadura_m"], places=3)
        nec = pc.fuerza_cola_rotacion_n(w, cg, D["tren"]["x_principales_m"],
                                        c["horizontal"]["x_borde_ataque_m"] + 0.25 * c["horizontal"]["cuerda_m"])
        self.assertGreater(disp / nec, 1.3)
        self.assertEqual(D["mandos"]["incidencia_cola_deg"], 0.0)

    def test_alerones_y_timon(self):
        a, c, mn = D["ala"], D["cola"], D["mandos"]
        a_w = pc.pendiente_cl_rad(a["alargamiento"])
        al = mn["aleron"]
        tau = pc.eficacia_superficie(al["cuerda_rel"])
        self.assertAlmostEqual(tau, 0.49, delta=0.03)
        cl_da = pc.cl_delta_aleron(a_w, tau, a["cuerda_m"], a["superficie_m2"], a["envergadura_m"],
                                   al["y_interior_m"], al["y_exterior_m"])
        self.assertAlmostEqual(cl_da, 0.405, delta=0.02)
        med = (al["recorrido_arriba_deg"] + al["recorrido_abajo_deg"]) / 2
        p = pc.velocidad_alabeo_deg_s(cl_da, med, pc.cl_p_rectangular(a_w), 12.5, a["envergadura_m"])
        self.assertGreater(p, 45)                        # alabeo ágil incluso a la velocidad de aproximación
        self.assertLess(p, 120)
        # los alerones ocupan la pieza exterior de 750 mm (junta en y = 0,75 m) y dejan margen en la punta
        self.assertAlmostEqual(al["y_interior_m"], 0.75)
        self.assertLess(al["y_exterior_m"], a["envergadura_m"] / 2)
        # timón: 35 % del área del vertical, bisagra al 65 % de la cuerda
        v = c["vertical"]
        self.assertAlmostEqual(pc.area_trapecio(v["cuerda_raiz_m"], v["cuerda_punta_m"], v["altura_m"]) * mn["timon"]["area_rel_vertical"],
                               0.0525, delta=0.003)
        self.assertAlmostEqual(mn["timon"]["cuerda_rel_bisagra"] + mn["timon"]["area_rel_vertical"], 1.0)

    def test_larguero_actual_no_aguanta(self):
        """Documenta el pendiente S13. Si se cambia el tubo en parametros.json, este test debe actualizarse."""
        l = D["larguero"]
        m3 = pc.momento_raiz_nm(7.12, 0.8, 3.0, 3)
        self.assertAlmostEqual(m3 / 3, 6.32 * 9.81 * 3.0 / 8, places=6)       # wb²/8 de toda la vida
        self.assertGreater(pc.tension_tubo_mpa(m3, 12, 10), l["tension_admisible_mpa"])
        self.assertEqual((l["od_mm"], l["id_mm"]), (12, 10))                    # decisión del propietario
        tira, tubo, flecha = pc.seccion_reforzada(m3, 1.5, l)                   # mismo tubo + tiras de carbono
        self.assertGreater(l["tension_admisible_mpa"] / max(tira, tubo), 1.5)
        self.assertLess(flecha / 3, 0.03)

    def test_seccion_reforzada_sin_tiras_es_el_tubo(self):
        l = json.loads(json.dumps(D["larguero"]))
        l["platabanda_propuesta"]["ancho_mm"] = 0
        _, tubo, flecha = pc.seccion_reforzada(23.0, 1.5, l)
        self.assertAlmostEqual(tubo, pc.tension_tubo_mpa(23.0, 12, 10), places=6)
        self.assertAlmostEqual(flecha, pc.flecha_punta_m(23.0, 1.5, 70, 12, 10), places=6)

    def test_flecha_de_mensula(self):
        # q = 10 N/m, L = 1 m, tubo macizo de 20 mm, E = 70 GPa: qL⁴/8EI
        i = math.pi * 20 ** 4 / 64 * 1e-12
        self.assertAlmostEqual(pc.flecha_punta_m(5.0, 1.0, 70, 20, 0), 10 / (8 * 70e9 * i), places=9)

    def test_tablas_se_generan(self):
        for f in (pc.tabla_empuje, pc.tabla_crucero, pc.tabla_masas, pc.tabla_electrico, pc.tabla_diseno, pc.tabla_estabilidad, pc.tabla_estructura):
            self.assertIn("\n", f(D))


if __name__ == "__main__":
    unittest.main()
