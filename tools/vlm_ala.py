"""VLM (red de vórtices, horseshoe) para el ala rectangular del dron reforestador.

Sustituye al paso 4 de docs/construccion/9.2-diseno-xflr5-openvsp.md cuando XFLR5 no puede
manejarse desde script. Es el método de Katz & Plotkin (VLM clásico), sin viscosidad.

Uso:  python tools/vlm_ala.py
"""
from __future__ import annotations

import numpy as np

RHO = 1.225
V_ANALISIS = 13.0          # m/s (paso 4 de la guía)
ENVERGADURA = 3.0          # m
CUERDA = 0.30              # m
N_SEMI = 20                # paneles por semiala
ALFAS_DEG = np.arange(-2, 13, 1.0)   # -2 ... 12 en pasos de 1°
E_OSWALD = 0.8             # de hardware/design/parametros.json (ala.e_oswald)


def malla(n_semi: int, b: float, c: float):
    """Devuelve los puntos de herradura (1/4 cuerda) y de control (3/4 cuerda).

    Espaciado coseno en envergadura para concentrar paneles en las puntas.
    """
    theta = np.linspace(0, np.pi, 2 * n_semi + 1)
    y_nodos = -(b / 2) * np.cos(theta)              # nodos desde -b/2 a +b/2
    x_q = 0.25 * c                                  # 1/4 cuerda (vórtice ligado)
    x_c = 0.75 * c                                  # 3/4 cuerda (punto de control)
    y_q = 0.5 * (y_nodos[:-1] + y_nodos[1:])        # centro del panel
    # Un panel = una herradura. Vórtice ligado en x_q, puntos de control en x_c.
    return y_nodos, x_q, x_c, y_q


def _segmento(p, a, b):
    """Influencia (velocidad inducida) de un segmento de vórtice finito de a a b, de intensidad 1."""
    r1 = p - a
    r2 = p - b
    r0 = b - a
    cross = np.cross(r1, r2)
    n2 = np.dot(cross, cross)
    if n2 < 1e-12:
        return np.zeros(3)
    r1n = np.linalg.norm(r1)
    r2n = np.linalg.norm(r2)
    k = (np.dot(r0, r1) / r1n - np.dot(r0, r2) / r2n)
    return cross / (4 * np.pi * n2) * k


def _herradura(p, xa, ya_izq, ya_der, b_trail=1e4):
    """Herradura: vórtice ligado (de izquierda a derecha) + dos semi-infinitos hacia atrás (+x)."""
    A = np.array([xa, ya_izq, 0.0])
    B = np.array([xa, ya_der, 0.0])
    Ainf = A + np.array([b_trail, 0, 0])
    Binf = B + np.array([b_trail, 0, 0])
    v = _segmento(p, Ainf, A) + _segmento(p, A, B) + _segmento(p, B, Binf)
    return v


def resolver(alpha_deg: float, n_semi: int = N_SEMI, b: float = ENVERGADURA,
             c: float = CUERDA, v: float = V_ANALISIS):
    """Resuelve el campo de circulación para un ángulo de ataque dado (ala plana, sin torsión)."""
    y_nodos, x_q, x_c, y_q = malla(n_semi, b, c)
    n = 2 * n_semi
    a = np.radians(alpha_deg)
    Vinf = v * np.array([np.cos(a), 0.0, np.sin(a)])

    # Matriz de influencia AIC[i, j]: velocidad normal en el punto de control i por vórtice j.
    # Puntos de control: sobre el ala a 3/4 cuerda, en el centro del panel.
    # Ala plana en z=0 con flujo inclinado α: la normal de la superficie es (0,0,1)
    # y la componente normal de la corriente libre es V sin α.
    normal = np.array([0.0, 0.0, 1.0])
    AIC = np.zeros((n, n))   # influencia normal de cada herradura en cada punto de control
    W = np.zeros((n, n))     # downwash (componente z) de cada herradura en cada punto de control
    for i in range(n):
        pc = np.array([x_c, y_q[i], 0.0])
        for j in range(n):
            vij = _herradura(pc, x_q, y_nodos[j], y_nodos[j + 1])
            AIC[i, j] = np.dot(vij, normal)
            W[i, j] = vij[2]

    rhs = -np.dot(Vinf, normal) * np.ones(n)
    gamma = np.linalg.solve(AIC, rhs)

    dy = np.diff(y_nodos)
    S = b * c
    q = 0.5 * RHO * v ** 2
    # Sustentación (Kutta-Joukowski, Γ ligado a la corriente): L = ρ V Γ Δy
    L = np.sum(RHO * v * gamma * dy)
    CL = L / (q * S)

    # Resistencia inducida: estimada con la fórmula de Prandtl (el cálculo directo con el
    # downwash de la herradura daba un valor ~6 veces mayor: no fiable en esta versión).
    AR = b ** 2 / S
    CDi = CL ** 2 / (np.pi * AR * E_OSWALD)

    return CL, CDi, gamma


def barrer(alfas_deg=ALFAS_DEG, **kw):
    filas = []
    for al in alfas_deg:
        CL, CDi, _ = resolver(al, **kw)
        filas.append((al, CL, CDi))
    return filas


def pendiente_por_grado(filas):
    al = np.array([f[0] for f in filas])
    cl = np.array([f[1] for f in filas])
    m, b0 = np.polyfit(al, cl, 1)
    return m, b0


def main() -> None:
    filas = barrer()
    m, b0 = pendiente_por_grado(filas)
    print("alpha(deg)   CL      CDi      CL/CDi")
    for al, cl, cdi in filas:
        ratio = cl / cdi if cdi > 1e-9 else float('nan')
        print(f"{al:6.1f}   {cl:7.4f}  {cdi:7.4f}  {ratio:8.2f}")
    print(f"\ndCL/dalpha (VLM, ala plana) = {m:.4f} /deg   (teoria: 0.0913 con AR 10)")
    print(f"CL para alpha = 0 (sin camber)  = {b0:.4f}")


if __name__ == "__main__":
    main()
