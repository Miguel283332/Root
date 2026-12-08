"""CLmax 3D del ala con línea sustentadora NO lineal y el polar 2D de NeuralFoil.

Sustituye el factor 0,9 de `polar_2d.py` (CLmax_ala ≈ 0,9·CLmax_2D): aquí cada sección del ala usa su
curva CL(α) 2D (con pérdida) y el ala se resuelve con herraduras de vórtices (Phillips y Snyder).

    python tools/clmax_ala.py

Requiere: pip install neuralfoil. El resultado es tan bueno como el polar 2D (surrogate de XFoil):
**no sustituye a XFoil/XFLR5**.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from polar_2d import RUTA_PERFIL, leer_perfil, NU_AIRE, V as V_ANALISIS, CUERDA  # noqa: E402

try:
    import neuralfoil as nf
except ImportError:  # pragma: no cover
    sys.exit("Falta neuralfoil: pip install neuralfoil")

ENVERGADURA = 3.0
N_SEMI = 30          # estaciones por semiala


def tabla_polar_xfoil(*archivos: str):
    """Polar 2D leído de ficheros de salida de XFoil (`PACC`): devuelve (α [°], CL)."""
    filas = []
    for ruta in archivos:
        for linea in Path(ruta).read_text(encoding="latin-1").splitlines():
            p = linea.split()
            if len(p) == 7:
                try:
                    filas.append((float(p[0]), float(p[1])))
                except ValueError:
                    pass
    filas.sort()
    return np.array([f[0] for f in filas]), np.array([f[1] for f in filas])


def tabla_polar(re: float, n_crit: float = 9.0, model: str = "xlarge"):
    coords = leer_perfil(RUTA_PERFIL)
    alfas = np.arange(-10, 26.01, 0.25)
    r = nf.get_aero_from_coordinates(coords, alfas, re, n_crit=n_crit, model_size=model)
    return alfas, np.asarray(r["CL"])


def _malla(n_semi: int, b: float):
    theta = np.linspace(0, np.pi, 2 * n_semi + 1)
    yn = -(b / 2) * np.cos(theta)                      # nodos
    yc = 0.5 * (yn[:-1] + yn[1:])                      # puntos de control (centro de panel)
    d = yc[:, None]
    # downwash de las dos patas de cada herradura sobre cada punto de control, por unidad de Γ
    K = (1 / (4 * np.pi)) * (1 / (d - yn[None, :-1]) - 1 / (d - yn[None, 1:]))
    return yn, yc, np.diff(yn), K


def resolver_ll(alfa_deg: float, alfas2d, cl2d, n_semi: int = N_SEMI, b: float = ENVERGADURA, c: float = CUERDA,
                v: float = V_ANALISIS, gamma0=None, iteraciones: int = 200, tol: float = 1e-9):
    """Resuelve la línea sustentadora no lineal con Newton amortiguado.

    Devuelve (CL del ala, CL local de cada estación, α efectivo local en °, convergió, y, Γ).
    """
    yn, yc, dy, K = _malla(n_semi, b)
    n = len(yc)
    k_deg = 180 / np.pi
    dcl2d = np.gradient(cl2d, alfas2d)                 # pendiente del polar por grado
    gamma = np.zeros(n) if gamma0 is None else np.array(gamma0, dtype=float)

    def residuo(g):
        a_ef = alfa_deg - k_deg * (K @ g) / v
        return g - 0.5 * v * c * np.interp(a_ef, alfas2d, cl2d), a_ef

    r, a_ef = residuo(gamma)
    conv = False
    for _ in range(iteraciones):
        if np.max(np.abs(r)) < tol:
            conv = True
            break
        J = np.eye(n) + 0.5 * c * np.interp(a_ef, alfas2d, dcl2d)[:, None] * k_deg * K
        try:
            paso = np.linalg.solve(J, -r)
        except np.linalg.LinAlgError:
            break
        t = 1.0
        while t > 1e-3:                                 # búsqueda lineal: exige que el residuo baje
            g_new = gamma + t * paso
            r_new, a_new = residuo(g_new)
            if np.linalg.norm(r_new) < np.linalg.norm(r):
                break
            t /= 2
        gamma, r, a_ef = g_new, r_new, a_new
    cl_loc = np.interp(a_ef, alfas2d, cl2d)
    cl_ala = 2 * np.sum(gamma * dy) / (v * b * c)
    return cl_ala, cl_loc, a_ef, conv, yc, gamma


def barrido(re: float = 2.6e5, n_crit: float = 9.0, model: str = "xlarge", polar_xfoil=None, alfa_max: float = 20.0):
    """Barrido de α del ala. Con `polar_xfoil` (lista de ficheros de XFoil) usa ese polar en vez de NeuralFoil."""
    if polar_xfoil:
        alfas2d, cl2d = tabla_polar_xfoil(*polar_xfoil)
    else:
        alfas2d, cl2d = tabla_polar(re, n_crit, model)
    i2 = int(np.argmax(cl2d))
    cl2d_max, alfa2d_max = float(cl2d[i2]), float(alfas2d[i2])
    out = []
    gamma = None
    for a in np.arange(0, alfa_max + 0.01, 0.5):    # continuación: cada α parte de la solución anterior
        cl_a, cl, a_ef, ok, yc, g = resolver_ll(a, alfas2d, cl2d, gamma0=gamma)
        if ok:
            gamma = g
        out.append((a, cl_a, float(np.max(a_ef)), bool(ok), float(yc[int(np.argmax(a_ef))])))
    return cl2d_max, alfa2d_max, out


def main() -> None:
    re = V_ANALISIS * CUERDA / NU_AIRE
    xf = sys.argv[1:]                                 # ficheros de polar de XFoil (opcional)
    # con XFoil el polar llega solo hasta α = 18°: limitamos el barrido para no extrapolar
    cl2d_max, a2d, out = barrido(re, polar_xfoil=xf or None, alfa_max=17.0 if xf else 20.0)
    print(f"Re = {re:,.0f}; polar 2D de {'XFoil' if xf else 'NeuralFoil'}: CLmax 2D = {cl2d_max:.3f} a α = {a2d:.2f}°")
    print("alfa   CL_ala   alfa_ef_max(°)   convergió")
    for a, cl, aef, ok, y in out:
        if a % 2 == 0 or a >= 10:
            print(f"{a:5.1f}  {cl:7.4f}  {aef:7.2f}         {'sí' if ok else 'NO'}")
    validos = [(a, cl) for a, cl, _, ok, _ in out if ok]
    a3, cl3 = max(validos, key=lambda t: t[1])
    pendiente = np.polyfit([a for a, _ in validos if 1 <= a <= 6], [cl for a, cl in validos if 1 <= a <= 6], 1)[0]
    # inicio de pérdida: primera α a la que alguna estación alcanza el ángulo de CLmax 2D
    ini = next((a for a, _, aef, ok, _ in out if aef >= a2d), None)
    print(f"\nCLmax 3D (línea sustentadora no lineal) = {cl3:.3f} a α = {a3:.1f}°  "
          f"-> {cl3 / cl2d_max:.3f} del CLmax 2D (el factor supuesto era 0,90)")
    print(f"Pendiente 3D = {pendiente:.4f} /°")
    if ini is not None:
        cl_ini = next(cl for a, cl, _, _, _ in out if a == ini)
        print(f"Primera estación en pérdida a α = {ini:.1f}° (CL ala = {cl_ini:.3f})")


if __name__ == "__main__":
    main()
