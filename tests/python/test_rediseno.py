"""Diseño vigente (docs/rediseno-tubos.md): tubos ya comprados, sin tiras de carbono."""
import math
import unittest

import _ruta  # noqa: F401
import fuselaje as fu
import perf_calc as pc

D = pc.cargar()


class PruebasRediseno(unittest.TestCase):
    def test_solo_se_usan_los_tubos_comprados(self):
        l, f = D["larguero"], D["fuselaje"]
        self.assertEqual((l["od_mm"], l["id_mm"], l["longitud_mm"], l["cantidad"]), (12, 10, 1000, 4))
        usados = 2 * 2 * l["central"]["semilongitud_m"] + 2 * (l["exterior"]["y_fin_m"] - l["exterior"]["y_inicio_m"])
        self.assertAlmostEqual(usados, 4.0)                        # los 4 tubos enteros, sin cortar
        v = l["vaina"]
        self.assertLessEqual(f["botalon_longitud_m"] + 2 * (v["y_fin_m"] - v["y_inicio_m"]), 0.99)   # 1 m menos los cortes

    def test_larguero_a_3g(self):
        e = pc.estructura_ala(D, 3)
        for k in ("central", "vaina", "exterior", "fin_varilla"):
            self.assertGreaterEqual(D["larguero"]["tension_admisible_mpa"] / e[k], 1.5, k)
        # también al peso máximo
        m = pc.estructura_ala(D, 3, D["mision"]["mtow_max_kg"])
        self.assertGreaterEqual(D["larguero"]["tension_admisible_mpa"] / m["exterior"], 1.5)
        self.assertLess(pc.estructura_ala(D, 1)["flecha"], 0.10)

    def test_el_ensayo_de_cada_tubo_cubre_el_vuelo_a_3g(self):
        e = pc.estructura_ala(D, 3)
        self.assertGreaterEqual(pc.ensayo_tubo(D)[0], 1.25 * max(e["exterior"], e["fin_varilla"], e["central"]))
        self.assertLessEqual(pc.ensayo_tubo(D)[0], D["larguero"]["tension_admisible_mpa"])   # sin pasarse

    def test_la_flecha_coincide_con_la_mensula_uniforme(self):
        # con la misma rigidez en toda el ala, la integral debe dar q·L⁴/8EI
        import copy
        d = copy.deepcopy(D)
        l = d["larguero"]
        l["central"]["semilongitud_m"] = 0
        l["varilla_interior"]["y_fin_m"] = 0
        l["exterior"]["y_fin_m"] = 1.5
        e = pc.estructura_ala(d, 1)
        self.assertAlmostEqual(e["flecha"], pc.flecha_punta_m(e["m_raiz"], 1.5, l["modulo_e_gpa"], 12, 10), places=4)

    def test_dos_tubos_superpuestos(self):
        area = math.pi / 4 * (144 - 100)
        self.assertAlmostEqual(pc.par_de_tubos_inercia_mm4(12, 10, 20), 2 * (pc.tubo_inercia_mm4(12, 10) + area * 100))

    def test_configuraciones_dentro_de_limites(self):
        lo, hi = D["masas_kg"]["objetivo_cg_frac_mac"]
        siembra, larga = pc.configuraciones(D)
        for c in (siembra, larga):
            self.assertLessEqual(c["mtow"], D["mision"]["mtow_diseno_kg"])
            self.assertTrue(lo <= c["cg"] <= hi and lo <= c["cg_vacio"] <= hi)
            self.assertLess(abs(c["cg"] - c["cg_vacio"]), 0.01)    # vaciar la tolva no mueve el CG
        self.assertGreater(siembra["carga"], 2.5)
        self.assertGreater(larga["min_48"], 90)

    def test_las_bolas_caben_en_la_tolva_y_la_tolva_en_el_fuselaje(self):
        t, f = D["tolva"], D["fuselaje"]
        self.assertGreaterEqual(pc.capacidad_tolva(D)[1], D["mision"]["bolas"])
        self.assertLessEqual(t["ancho_interior_m"] + 0.02, f["seccion_max_ancho_m"])
        self.assertLessEqual(t["diametro_disco_m"], t["ancho_interior_m"])
        self.assertLessEqual(t["altura_m"] + 0.05 + 0.005, f["z_techo_m"] - f["z_panza_m"])

    def test_fuselaje_todo_cabe(self):
        for pieza, mm in fu.huecos(D).items():
            self.assertGreaterEqual(mm, 1.0, pieza)

    def test_fuselaje_sin_codos_ni_cierres_bruscos(self):
        f = D["fuselaje"]
        for lado, g in fu.pendientes_deg(f).items():
            self.assertLess(g, 12, lado)
        xs = [-0.35 + 0.005 * i for i in range(261)]                # tras la punta redonda, hasta el final
        for k in range(3):
            y = [fu.seccion(f, x)[k] for x in xs]
            giro = [abs(math.atan((c - b) / 0.005) - math.atan((b - a) / 0.005)) for a, b, c in zip(y, y[1:], y[2:])]
            self.assertLess(math.degrees(max(giro)), 2)

    def test_fuselaje_medidas_y_resistencia(self):
        f = D["fuselaje"]
        te, pa, an, _ = fu.seccion(f, 0.08)
        self.assertAlmostEqual(te - pa, f["seccion_max_alto_m"])
        self.assertAlmostEqual(an, f["seccion_max_ancho_m"])
        te, pa, an, r = fu.seccion(f, f["x_final_m"])
        self.assertAlmostEqual(te - pa, f["seccion_final_m"])
        self.assertAlmostEqual(r, f["seccion_final_m"] / 2)
        self.assertAlmostEqual(fu.resistencia(D)["cd0"], D["resistencia_parasita"]["fuselaje"], delta=0.0001)

    def test_sumas(self):
        r = D["resistencia_parasita"]
        self.assertAlmostEqual(sum(v for v in r.values() if not isinstance(v, str)), D["ala"]["cd0"], places=6)
        ala = next(c["masa"] for c in D["masas_kg"]["componentes"] if c["nombre"] == "Ala")
        self.assertAlmostEqual(sum(D["masas_kg"]["desglose_ala_kg"].values()), ala, places=3)

    def test_tren(self):
        t = D["tren"]
        cg = pc.masas_y_cg(D["masas_kg"]["componentes"], D["masas_kg"]["carga_util"])[1]
        hol = t["eje_a_suelo_m"] - D["propulsion"]["helice_diametro_in"] * pc.IN / 2
        golpe = pc.cabeceo_max_sin_golpe_deg(hol, t["x_plano_helice_m"] - t["x_principales_m"])
        self.assertGreaterEqual(hol, 0.100)
        self.assertGreater(golpe, t["cabeceo_despegue_max_deg"])
        self.assertGreater(pc.vuelco_atras_deg(t["x_principales_m"], cg, t["eje_a_suelo_m"]), golpe)  # no cae solo sobre la hélice

    def test_elevador_levanta_el_morro_a_12_m_s(self):
        c, e = D["cola"], D["mandos"]["elevador"]
        h = c["horizontal"]
        cg = pc.masas_y_cg(D["masas_kg"]["componentes"], D["masas_kg"]["carga_util"])[1]
        disp = (pc.fuerza_cola_n(12, c["horizontal_m2"], pc.pendiente_cl_rad(h["envergadura_m"] / h["cuerda_m"]),
                                 pc.eficacia_superficie(e["cuerda_rel"]), e["recorrido_deg"])
                * e["envergadura_m"] / h["envergadura_m"])
        nec = pc.fuerza_cola_rotacion_con_ala_n(D, pc.peso_n(D["mision"]["masa_calculo_prestaciones_kg"]), cg, 12)
        self.assertGreater(disp / nec, 1.25)

    def test_diedro_equivalente(self):
        a, y = D["ala"], D["larguero"]["central"]["semilongitud_m"]
        eq = a["diedro_panel_exterior_deg"] * (1 - (y / (a["envergadura_m"] / 2)) ** 2)
        self.assertAlmostEqual(eq, a["diedro_semiala_deg"], delta=0.15)

    def test_electrico(self):
        p, b = D["propulsion"], D["bateria"]
        i = p["potencia_max_w"] / (p["celdas"] * b["v_min_celda"])
        self.assertLess(i, p["corriente_max_a"])
        self.assertGreaterEqual(p["esc_corriente_continua_a"] / i, 1.25)

    def test_tablas_se_generan(self):
        for f in (pc.tabla_empuje, pc.tabla_crucero, pc.tabla_masas, pc.tabla_electrico, pc.tabla_diseno,
                  pc.tabla_estabilidad, pc.tabla_estructura, pc.tabla_configuraciones):
            self.assertIn("\n", f(D))


if __name__ == "__main__":
    unittest.main()
