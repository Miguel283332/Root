# Hoja de diseño (línea base)

> 🛑 **El diseño no está cerrado: falta la estructura del ala.** El larguero Ø12/10 se mantiene, pero solo no aguanta la flexión, y la unión central
> no está calculada ([S13](discrepancias-y-pendientes.md)). La aerodinámica, la geometría y los mandos sí están definidos.

Resume **la línea base** del dron reforestador: dimensiones, decisiones y cifras. Es una **línea base de primera
aproximación**: lo no medido ni validado está marcado. Cada fila apunta al documento donde está el detalle y la
justificación. Las cifras se reproducen con `python3 tools/perf_calc.py` y salen de
[`hardware/design/parametros.json`](../hardware/design/parametros.json); el modelo está en
[`tools/openvsp/avion_base.vsp3`](../tools/openvsp/README.md).

## Configuración

Ala fija de 3 m, **motor pusher** en la cola, **cola convencional** (horizontal + vertical), tren triciclo fijo, tolva y tambor
bajo el CG. Fase 1: vuelo manual (ESP32). Fase 2: ArduPilot + Raspberry Pi 5.

## Ala
| Parámetro | Valor | Detalle |
|---|---|---|
| Envergadura / cuerda / superficie / AR | 3,00 m / 0,30 m / 0,90 m² / 10 | [2.1](02-diseno-aerodinamico-estructural.md) |
| Perfil | Clark Y de 12 % (36 mm), rectangular | [9.2b](construccion/9.2b-resultados-ala-vlm.md) |
| Barrido / torsión | 0° / 0° | [9.2c](construccion/9.2c-modelo-openvsp.md) |
| **Incidencia** | **4° constante** (nivela el fuselaje a ≈ 48 km/h) | [Decisiones §2](decisiones-de-diseno.md), [9.2d](construccion/9.2d-estabilidad-y-mandos.md) |
| **Diedro** | **3° por semiala** (6° en total); punta 79 mm sobre la raíz | [Decisiones §5](decisiones-de-diseno.md#5-diedro-del-ala-decidido-3-por-semiala) |
| Construcción | 4 piezas de 750 mm, larguero de carbono al 25 % de cuerda (**Ø12/10, decidido; necesita refuerzo: S13**), **unión central angulada a 6°**: pieza impresa en PETG de ≈ 150 mm y caras de raíz cortadas a 3° (≈ 30–50 g, sin imprimir) | [9.3](construccion/9.3-ala.md), S10 |
| **Alerones** | 25 % de cuerda, 75 × 670 mm cada uno, de y = 0,75 a 1,42 m; 20° arriba / 12° abajo | [9.2d](construccion/9.2d-estabilidad-y-mandos.md) |
| Flaps | No lleva | S3 |
| CLmax (ala) / pérdida | **≈ 1,33** (línea sustentadora con el polar de XFoil 6.99 real: CLmax 2D 1,40; requisito ≥ 1,2) / ≈ 34,6 km/h a 6,9 kg | [9.2b](construccion/9.2b-resultados-ala-vlm.md) |

## Fuselaje y motor
| Parámetro | Valor | Detalle |
|---|---|---|
| Longitud | 1,40 m, de x = −0,45 a +0,95 m (ala en x = 0) | [9.2c](construccion/9.2c-modelo-openvsp.md) |
| Forma | Fusiforme, 7 secciones elípticas; máximo 150 × 120 mm; cono de cola continuo hasta 40 × 40 mm | [9.2c §3](construccion/9.2c-modelo-openvsp.md) |
| Botalón | Tubo de carbono Ø16 mm, 500 mm, bajo una **carena impresa en LW-PLA de 0,8 mm** en 3 segmentos (≈ 42 g estimados, aún no incluidos en la tabla de masas) | [9.4](construccion/9.4-fuselaje-cola-y-motor.md), S11 |
| Motor / hélice | BR4114 400 KV, hélice 18 × 5,5, en el extremo del botalón sobre el eje; plano de la hélice a x ≈ 0,97 m (estimado) | [Propulsión](propulsion.md) |

## Cola
| Parámetro | Valor | Detalle |
|---|---|---|
| Horizontal | 0,60 × 0,32 m (0,192 m²), borde de ataque en x = 0,55 m, **incidencia 0°** | [9.2c](construccion/9.2c-modelo-openvsp.md) |
| **Elevador** | 31 % de cuerda (100 mm), 2 × 255 mm con hueco central de 70 mm; ± 20° | [9.2d](construccion/9.2d-estabilidad-y-mandos.md) |
| Vertical | Trapecio 0,15 m²: altura 0,40 m, cuerda 0,46 → 0,29 m, barrido 28°, raíz en x = 0,42 m | [9.2c](construccion/9.2c-modelo-openvsp.md) |
| **Timón** | 35 % de la cuerda local, ≈ 0,05 m²; ± 25° | [9.2d](construccion/9.2d-estabilidad-y-mandos.md) |
| Descartadas | Cola en V invertida y en T; aleta ventral | [Decisiones §3 y §4](decisiones-de-diseno.md) |

## Tren
| Parámetro | Valor | Detalle |
|---|---|---|
| Configuración | Triciclo fijo, vía 0,60 m | [2.4](02-diseno-aerodinamico-estructural.md) |
| **Patas** | **Principales 280 mm** (x = +0,12 m), **morro ≈ 254 mm**; ruedas Ø85 / Ø60 mm | [Decisiones §3](decisiones-de-diseno.md#geometría-real-del-tren-y-la-hélice-cálculo-añadido-al-construir-el-modelo), S12 |
| Holgura de la hélice / cabeceo máximo | 103 mm / 7,5° (cabeceo de despegue limitado a 5°) | idem |

## Masas, CG y estabilidad
| Parámetro | Valor | Detalle |
|---|---|---|
| MTOW de diseño / máximo | 7,1 kg / 7,5 kg (7,12 kg con la tabla 2.2) | [2.2](02-diseno-aerodinamico-estructural.md) |
| CG | x = +80 mm (**26,7 % MAC**); rango objetivo 25–30 % | `python3 tools/perf_calc.py masas` |
| Punto neutro / margen estático | 38,7 % MAC / **12 %** MAC; CG trasero máximo 33,6 % MAC | [9.2d](construccion/9.2d-estabilidad-y-mandos.md) |
| Coeficientes de cola | V_H = 0,39; V_V = 0,030 | [Decisiones §4](decisiones-de-diseno.md) |
| Estabilidad de alabeo | Cl_β = −0,063 /rad; Cl_β/Cn_β ≈ 1,05 | [Decisiones §5](decisiones-de-diseno.md#5-diedro-del-ala-decidido-3-por-semiala) |

## Prestaciones (modelo optimista, ±25 %)
| Parámetro | Valor |
|---|---|
| Crucero | 45–50 km/h; potencia 122–142 W; autonomía **87–75 min** y alcance ≈ 63–65 km |
| Pérdida | ≈ 34,6 km/h (CLmax ≈ 1,33); el diseño usa CLmax 1,2 (36,4 km/h) como valor conservador |
| Carrera de despegue | ≈ 17 m (MTOW 7,1 kg) |
| Empuje estático a gas pleno | 5,8 kgf (empuje/peso ≈ 0,8) |

Las patas de 280 mm cuestan entre 1,4 y 6,6 min de autonomía según el canto frontal del perfil (4–20 mm); ver
[Decisiones §3](decisiones-de-diseno.md#geometría-real-del-tren-y-la-hélice-cálculo-añadido-al-construir-el-modelo).

## Lo que queda abierto (no se puede cerrar sin medir o construir)

0. **Cerrar la estructura del ala (S13)**: refuerzo del larguero Ø12/10, unión central y prueba de carga. Bloquea el corte del ala.
1. **Confirmar en XFLR5**: VLM del ala y análisis de estabilidad del avión completo (el CLmax 2D y α₀ ya están validados con XFoil real) ([9.2b](construccion/9.2b-resultados-ala-vlm.md), [9.2d](construccion/9.2d-estabilidad-y-mandos.md)).
2. **Imprimir y pesar** la unión central del ala (S10) y la carena del cono de cola (S11): sus masas son estimaciones y no están en la tabla 2.2.
3. **Medir con el avión montado**: altura del ala sobre el botalón, caída de la pata doblada en L, plano de la hélice, masa real y CG (S12, S8).
4. **Plantillas PDF a escala 100 %** del perfil, planta y mandos (9.2, paso 7).
5. Ajustar **recorridos y trim** de los mandos en los primeros vuelos ([9.9](construccion/9.9-primeros-vuelos-manuales.md)).

Los pendientes de seguridad, compra y documentación están en [Discrepancias y pendientes](discrepancias-y-pendientes.md).
