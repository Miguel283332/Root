"""Polar 2D del perfil Clark Y con NeuralFoil y estimación de CLmax del ala (3D).

Uso:  python tools/polar_2d.py
Requiere: pip install -r tools/requirements-analisis.txt

Coordenadas: docs/construccion/datos/clarky_selig.dat (Clark Y de OpenVSP 3.56 en formato Selig).
Es un surrogate (red neuronal) entrenado con XFoil: orientativo, no sustituye a XFoil/XFLR5.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

RUTA_PERFIL = Path(__file__).resolve().parents[1] / "docs/construccion/datos/clarky_selig.dat"
NU_AIRE = 1.5e-5          # m²/s
V = 13.0                  # m/s (caso de la guía 9.2)
CUERDA = 0.30             # m
S = 0.9                   # m²
AR = 10.0
MASA = 6.9                # kg (masa de cálculo de prestaciones)
RHO = 1.225
FACTOR_3D = 0.9           # CLmax_ala ≈ 0,9 · CLmax_2D (ala recta, sin barrido)


def importar_neuralfoil():
    """Importa NeuralFoil solo cuando hace falta (el resto del módulo solo necesita numpy)."""
    try:
        import neuralfoil
    except ImportError:
        sys.exit("Falta neuralfoil: pip install -r tools/requirements-analisis.txt")
    return neuralfoil


def leer_perfil(ruta: Path) -> np.ndarray:
    """Devuelve coordenadas en orden Selig (extradós del borde de salida al de ataque y luego intradós)."""
    bloques, cur = [], []
    for ln in open(ruta, encoding="latin-1"):
        p = ln.split()
        if len(p) == 2:
            try:
                cur.append((float(p[0]), float(p[1])))
            except ValueError:
                pass
        elif cur:
            bloques.append(cur)
            cur = []
    if cur:
        bloques.append(cur)
    bloques = [b for b in bloques if len(b) > 10]
    if len(bloques) == 1:                              # ya viene en formato Selig (un solo bloque)
        return np.array(bloques[0])
    up, lo = np.array(bloques[0]), np.array(bloques[1])  # Lednicer: extradós e intradós por separado
    return np.vstack([up[::-1], lo[1:]])


def main() -> None:
    coords = leer_perfil(RUTA_PERFIL)
    re = V * CUERDA / NU_AIRE
    alfas = np.arange(-6, 20.5, 0.5)
    r = importar_neuralfoil().get_aero_from_coordinates(coords, alfas, re)
    cl = np.asarray(r["CL"])
    cd = np.asarray(r["CD"])

    print(f"Re = {re:,.0f}   (V = {V} m/s, c = {CUERDA} m)")
    print("alpha   CL      CD      CL/CD")
    for a, c, d in zip(alfas, cl, cd):
        if a % 2 == 0:
            print(f"{a:5.1f}  {c:7.4f}  {d:.5f}  {c / d:7.1f}")

    i = int(np.argmax(cl))
    clmax2d = float(cl[i])
    m = np.polyfit(alfas[(alfas > -2) & (alfas < 4)], cl[(alfas > -2) & (alfas < 4)], 1)
    alpha0 = -m[1] / m[0]
    print(f"\nCLmax 2D = {clmax2d:.3f} a α = {alfas[i]:.1f}°")
    print(f"Pendiente 2D = {m[0]:.4f} /° ; α0 (CL = 0) = {alpha0:.2f}°")

    # Pendiente 3D (Helmbold, AR 10) y CLmax del ala
    a2d = m[0] * 180 / math.pi
    a3d = a2d / (1 + a2d / (math.pi * AR))
    print(f"Pendiente 3D aprox. (AR {AR:g}) = {a3d * math.pi / 180:.4f} /°")
    clmax3d = FACTOR_3D * clmax2d
    print(f"CLmax ala ≈ {FACTOR_3D} · CLmax 2D = {clmax3d:.3f}")
    for f, nombre in ((0.85, "bajo"), (0.9, "central"), (0.95, "alto")):
        cl3 = f * clmax2d
        vs = math.sqrt(2 * MASA * 9.81 / (RHO * S * cl3))
        print(f"  factor {f:.2f} ({nombre}): CLmax {cl3:.3f} -> V_pérdida {vs * 3.6:.1f} km/h")


if __name__ == "__main__":
    main()
