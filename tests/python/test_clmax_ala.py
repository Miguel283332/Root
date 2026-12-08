"""Línea sustentadora no lineal (tools/clmax_ala.py), con un polar 2D sintético (sin depender de NeuralFoil
para los resultados, aunque el módulo lo importa)."""
import unittest

import numpy as np

import _ruta  # noqa: F401

try:
    import clmax_ala as ll
except (SystemExit, ImportError):                      # falta neuralfoil
    ll = None


def polar_lineal():
    al = np.arange(-10, 26.01, 0.25)
    return al, 0.1096 * (al + 3.7)


def polar_con_perdida(cl_max=1.4, a_perdida=12.0):
    al = np.arange(-10, 26.01, 0.25)
    cl = np.where(al <= a_perdida, 0.1096 * (al + 3.7), 0.1096 * (a_perdida + 3.7) - 0.02 * (al - a_perdida))
    cl = np.minimum(cl, cl_max)
    return al, cl


@unittest.skipIf(ll is None, "falta neuralfoil")
class PruebasLineaSustentadora(unittest.TestCase):
    def test_pendiente_de_un_ala_de_ar_10(self):
        al, cl = polar_lineal()
        c1 = ll.resolver_ll(2.0, al, cl)
        c2 = ll.resolver_ll(6.0, al, cl)
        self.assertTrue(c1[3] and c2[3])               # convergió
        pend = (c2[0] - c1[0]) / 4.0
        self.assertAlmostEqual(pend, 0.0897, delta=0.01)   # teoría de Prandtl: ≈ 0,0897 /°

    def test_cl_cero_en_el_angulo_de_sustentacion_nula(self):
        al, cl = polar_lineal()
        cl_a, *_ = ll.resolver_ll(-3.7, al, cl)
        self.assertAlmostEqual(cl_a, 0.0, delta=0.01)

    def test_el_ala_pierde_menos_que_el_perfil_y_empieza_por_donde_se_espera(self):
        al, cl = polar_con_perdida(1.4, 12.0)
        gamma = None
        mejor = 0.0
        for a in list(np.arange(0, 10, 2.0)) + list(np.arange(10, 20.01, 0.5)):
            cl_a, loc, a_ef, ok, yc, g = ll.resolver_ll(a, al, cl, gamma0=gamma)
            if ok:
                gamma = g
                mejor = max(mejor, cl_a)
        self.assertLess(mejor, 1.4)                    # el ala no supera el CLmax 2D
        self.assertGreater(mejor, 0.85 * 1.4)          # pero se queda cerca (alargamiento 10, rectangular)


if __name__ == "__main__":
    unittest.main()
