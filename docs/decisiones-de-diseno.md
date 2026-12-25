# Decisiones de diseño: motor, cola y despegue

> ✅ **Actualización:** el [rediseño con los tubos comprados](rediseno-tubos.md) sustituye la unión central y el diedro uniforme (§5) y el
> tren de aluminio (§3). Siguen vigentes el motor detrás, la incidencia de 4° y la cola convencional. Las cifras de esta página son las del diseño anterior.

Preguntas: ¿motor delante o detrás?, ¿cola en V o en T?, y ¿qué hace falta para parecerse al MQ-9 sin
complicar el primer avión? Las cifras salen de `python3 tools/perf_calc.py diseno`
(datos en [`hardware/design/parametros.json`](../hardware/design/parametros.json)); son
estimaciones de primera aproximación que hay que validar en XFLR5/OpenVSP.

## Resumen

| Decisión | Recomendación | Por qué, en una línea |
|---|---|---|
| Motor | **Detrás (pusher), como el MQ-9** — pero solo si se diseña el despegue para él (abajo) | Morro libre para batería/cámara y silueta MQ-9; la hélice en cola es el punto delicado |
| Cola | **Convencional (horizontal + vertical trapezoidal)**. **V invertida descartada** | Las superficies bajo el botalón exigen un tren más largo y pesado, y la V no ahorra superficie (§4) |
| Cola en T | **No** | Aleta pesada y flexible en foam, riesgo de entrada en pérdida profunda y no es del MQ-9 |
| Ala | **Incidencia de ~4°** (no estaba en el informe) | Con el fuselaje nivelado en crucero el ala ya da la sustentación |
| Diedro | **3° por semiala** (6° en total) — decidido en §5 | Sin estabilización electrónica en la fase 1 hace falta estabilidad de alabeo; cuesta solo ≈ 0,1 min de autonomía. Exige una unión central angulada ([S10](discrepancias-y-pendientes.md)) |
| Despegue | **Sin rotación brusca**: cabeceo ≤ 5° y holgura de hélice ≥ 70–100 mm | Con 50 mm la hélice toca el suelo a solo 3,7° |
| Tren y hélice | **Patas principales de 280 mm y de morro de ≈ 254 mm** (la guía: 180 y 200 mm) | Con la guía la hélice queda a +3 mm del suelo; con 280 mm, a 103 mm (§3) |
| Aleta ventral | **No** (descartada) | La de 100 × 100 mm no protege la hélice y una que sí (≈ 243 mm) es grande; basta la holgura de 103 mm y el límite de cabeceo (§3) |

## 1. Motor delante (tractor) o detrás (pusher)

El diseño actual es **pusher**: motor BR4114 y hélice 18 × 5,5 al final de un botalón de carbono de 500 mm,
batería y electrónica en el morro.

| Criterio | Pusher (actual, como el MQ-9) | Tractor (motor delante) |
|---|---|---|
| Parecido al MQ-9 | **Sí** | No |
| Morro | **Libre** para batería, RPi y cámara con vista despejada | Ocupado por motor y hélice |
| Flujo sobre el ala | **Limpio** (la estela no la perturba) | La estela aumenta algo la resistencia del fuselaje |
| Aire sobre la cola a baja velocidad | **No hay**: los mandos de cola son flojos al empezar a rodar | **Sí**: más control en la carrera de despegue |
| Golpe de hélice al rotar/aterrizar | **Riesgo real** (ver §3) | Casi nulo en cola; la hélice va delante de las ruedas |
| Refrigeración del motor | Peor: sin chorro de aire directo | Mejor |
| Centro de gravedad | El motor pesa 0,42 kg a +0,90 m: obliga a poner la batería de 1,4–1,5 kg en el morro | Motor delante: la batería se coloca cerca del CG, fuselaje más corto |
| Aterrizaje en el campo | Una hélice trasera se rompe con un mal aterrizaje de panza | La hélice delantera también, pero es más fácil reponer |
| Eficiencia | Puede ganar unos pocos % al aspirar la capa límite del fuselaje; **no es una ventaja demostrada** para este avión | Equivalente |

**Veredicto.** Para un **primer avión** el tractor sería más fácil y más perdonador. Pero el proyecto pide la
forma del MQ-9 y todo el sistema (batería y cámara en el morro, motor ya calculado en la cola) está
dimensionado para el pusher. **Se mantiene el pusher**, con tres condiciones que el informe no recogía:

1. **Despegar sin rotar** (incidencia del ala ≈ 4°, §2) y limitar el cabeceo a ≤ 5°.
2. **Holgura de hélice ≥ 70–100 mm**, no 50 mm (§3).
3. **Proteger la hélice**: se pensó en una aleta ventral o un patín de cola; al calcular la geometría real (§3) se
   sustituye por **patas más largas** (holgura de 103 mm) y el límite de cabeceo.

Si al construir el tren y medir la holgura no se consiguen, la alternativa limpia es pasar a tractor: se
reutilizan ala, tren, tolva y electrónica; solo cambian fuselaje y posición de batería.

## 2. Incidencia del ala (dato que faltaba)

El informe define el perfil y el CLmax pero **no el ángulo de incidencia** (el ángulo con que el ala se monta
respecto al eje del fuselaje). Con el Clark Y (sustentación nula a **−3,65°** según XFoil; el informe usaba −4,5°) y un
ala de alargamiento 10 la pendiente es ≈ 0,090 por grado:

| Situación | CL necesario | Ángulo de ataque del perfil |
|---|---:|---:|
| Crucero a 45 km/h | 0,79 | ≈ 5,1° |
| Crucero a 48 km/h | 0,69 | **≈ 4,0°** |
| Despegue a 1,2 × pérdida (43 km/h) | 0,83 | ≈ 5,6° |

Si el ala se monta con **~4° de incidencia**, el avión vuela **con el fuselaje nivelado a ≈ 48 km/h** (a 45 km/h
queda ≈ 1° con el morro alto y a 50 km/h ≈ 1° bajo) y **despega con ≈ 1,6° de rotación** sobre la incidencia.
Sin incidencia habría que cabecear ~4–5° en vuelo y ~5,6° al despegar.
(Con el α₀ del informe, −4,5°, estos valores eran 4,3° y 4,8°: la incidencia de 4° se mantiene.) Pasos: fijar 4° en XFLR5/OpenVSP ([9.2](construccion/9.2-diseno-xflr5-openvsp.md)), marcarlo en
las plantillas y montar el ala con calzos que den esos 4° ([9.3](construccion/9.3-ala.md)).

## 3. El problema de la hélice pusher en el despegue

Al rotar, el avión pivota sobre las ruedas principales (x = +0,12 m) y la hélice (x = +0,90 m) baja. Con un brazo de
0,78 m:

| Cabeceo | Holgura necesaria |
|---:|---:|
| 3,7° | 50 mm (**la del informe**) |
| 5° | 68 mm |
| 10° | 137 mm |
| 15° | 209 mm |

El valor por defecto de ArduPilot para subir tras rotar es **15°** (en la misión, `TAKEOFF` param1). Con 50 mm
de holgura la hélice se destrozaría. Cambios hechos en el repositorio: `TKOFF_LVL_PITCH = 5` y la misión de
ejemplo despega a 5° (`ardupilot/params/root_plane_base.parm`, `ardupilot/missions/sitl_siembra.waypoints`).
Para el avión real, además: patas principales más largas o motor elevado sobre el botalón hasta tener
**≥ 100 mm** de holgura a cabeceo nulo. El mismo cálculo vale para el **aterrizaje** (el enderezado a
`LAND_FLARE_ALT` = 3 m levanta el morro): conviene tocar con las ruedas principales y poco cabeceo.

### Geometría real del tren y la hélice (cálculo añadido al construir el modelo)

Con las medidas de la guía y la geometría del modelo ([9.2c](construccion/9.2c-modelo-openvsp.md)) la holgura de la
hélice **no sale**. Cálculo en `python3 tools/perf_calc.py diseno` (`holgura_helice_suelo_m`), medido desde el eje del
botalón: el suelo queda a `ala sobre el eje + espesor del ala (9 mm) + pata + radio de rueda` por debajo y la punta de la
hélice de 18" (radio 229 mm) a `radio − elevación del motor`.

- Pata de **180 mm** ([9.4b](construccion/9.4b-tren-de-aterrizaje.md)), rueda de Ø85 mm, ala a la altura del eje del botalón
  (como en el modelo) y motor sobre el eje: la punta de la hélice queda a **+3 mm del suelo**. Si la pata de 180 mm,
  una vez doblada en L, cae solo 150 mm, la hélice estaría **27 mm por debajo del suelo**. El objetivo es ≥ 70–100 mm.
- La **aleta ventral de 100 × 100 mm** tampoco protege: para tocar el suelo antes que la hélice a 5° de cabeceo tendría
  que bajar **≈ 243 mm** bajo el eje (el radio de la hélice más lo que desciende por estar más atrás).
- La guía no fija la **altura del ala sobre el botalón**, y de ella depende todo (±60 mm si el ala va en la parte alta
  o baja de la caja del fuselaje).

| Opción | Holgura (mm) | Pata principal | Aleta ventral necesaria a 5° | Momento morro abajo a gas pleno* | Comentario |
|---|---:|---:|---:|---:|---|
| Actual (pata 180 mm, motor en el eje) | **3** | 180 mm | 243 mm | 0 | No vale |
| **A) Patas de ≈ 280 mm, motor en el eje (DECIDIDA)** | 103 | **277 mm** | 243 mm | 0 | Lo más simple y sin tocar el motor; la pata de morro sube a ≈ 254 mm (la guía dice 200 mm) para que el avión quede nivelado |
| C) Motor 100 mm sobre el botalón, pata 180 mm | 103 | 177 mm | 143 mm | 5,7 N·m | Soporte alto en voladizo, y el empuje por encima del CG exige elevador en el despegue (CL de cola ≈ 0,5 a 13 m/s) |
| D) Pata 230 mm + motor 50 mm sobre el eje | 103 | 227 mm | 193 mm | 2,8 N·m | Reparte el esfuerzo; dos cambios a la vez |
| B) Ala baja (a 60 mm bajo el eje), pata 220 mm | 103 | 217 mm | 243 mm | 0 | Choca con la tolva centrada bajo el ala (9.4 paso 2) y con la unión central |

\* Empuje estático máximo 57 N (1200 W), CG supuesto a la altura del eje del botalón; orientativo.

**Decisión: opción A** — patas principales de **280 mm**, pata de morro de **≈ 254 mm** y **sin aleta ventral**.

- **Por qué A:** es la única que no toca el motor, el botalón ni el control en el despegue (C y D desplazan el empuje
  sobre el CG). Con 103 mm de holgura el avión puede cabecear **7,5°** antes de que la hélice toque el suelo (brazo de
  0,78 m), por encima del límite de 5° que ya impone ArduPilot (`TKOFF_LVL_PITCH = 5`).
- **Por qué sin aleta ventral:** la de 100 × 100 mm no cumple su función y una que sí la cumpla (≈ 243 mm de fondo) sería
  grande, con peso y resistencia, para proteger de un caso que la holgura y el límite de cabeceo ya cubren. La protección
  de la hélice queda en: holgura ≥ 100 mm, cabeceo de despegue ≤ 5° y cabeceo de toma ≤ 4–5° (`LAND_PITCH_DEG`).
- **Coste, que no es cero:** las patas son 100 mm más largas. Con un canto frontal de 4 mm (perfil en L de 4 mm) el CD0
  sube 0,0009 y la autonomía a 45 km/h baja **1,4 min de 87**; con 10 mm de canto, 3,4 min; con 20 mm, 6,6 min
  (`python3 tools/perf_calc.py diseno`). Conviene dejar el canto estrecho al viento o carenar las patas. La masa del tren
  (0,25 kg en la tabla 2.2) sube y no se ha pesado: con ≤ 0,07 kg de más el CG se mueve menos de 2 mm.
- **Material:** 2 × 280 + 254 = 814 mm de perfil de aluminio de 4 mm, más los dobleces en L: sigue cabiendo en el metro de la
  lista de compra, justo.
- Las cifras dependen de tres supuestos (caída vertical de la pata, ala a la altura del eje del botalón, plano de la
  hélice en x ≈ 0,97 m): **medirlos con el avión montado**.

## 4. Cola: convencional, V o T

Volúmenes de cola con la **geometría del modelo OpenVSP** (brazo desde el CG al centro aerodinámico de cada
superficie: 0,55 m el horizontal y 0,53 m el vertical; [9.2c](construccion/9.2c-modelo-openvsp.md)):

| Coeficiente | Valor | Rango habitual |
|---|---:|---|
| Horizontal V_H | 0,39 | 0,3–0,6 ✔ |
| Vertical V_V | 0,030 | 0,02–0,05 ✔ |

(La versión anterior de este documento daba 0,44 y 0,034 porque usaba un único brazo de 0,62 m, el
centroide de la cola, y un vertical de 250 × 600 mm. Las cifras salen de `python3 tools/perf_calc.py diseno`.)

La cola actual **está bien dimensionada**. Comparación de configuraciones:

| | Convencional (actual) | V invertida (MQ-9, **descartada**) | En T |
|---|---|---|---|
| Parecido al MQ-9 | Poco | **Sí** | No |
| Superficie necesaria | 0,19 + 0,15 = 0,34 m² | **0,34 m² a ~42°** (igual: no ahorra nada) | ≥ 0,34 m² y aleta más reforzada |
| Servos | 2 (profundidad, timón) | 2 (con mezcla) | 2 |
| Control | Independiente en cabeceo y guiñada | Mezclado: cada mando mueve las dos superficies; acopla guiñada y alabeo | Independiente |
| ArduPilot | Estándar | Soportado (`SERVOx_FUNCTION` 79/80 con `VTAIL_OUTPUT`; hay ejemplo `plane-vtail.parm`) | Estándar |
| Construcción en foam | **La más fácil** | Bisagras y ángulos más difíciles; más sensible a errores | Aleta alta y larga: se flexa; riesgo de flameo |
| Riesgo de pérdida profunda | No | No | **Sí** (el estabilizador queda en la estela del ala) |
| Protección de la hélice | No (añadir aleta ventral) | **Sí**: las superficies inferiores protegen la hélice | No |

**Veredicto.** **Cola convencional** (la aleta ventral se descartó, §3). Es lo más seguro para un primer avión de 7 kg
y no cambia ni una línea del código de ArduPilot. **V invertida: descartada en principio** (antes figuraba como
mejora opcional del Mk. 2) y **T: descartada**.

**Por qué se descarta la V invertida** (decidido al construir el modelo en OpenVSP, [9.2c](construccion/9.2c-modelo-openvsp.md)):

1. **Las superficies quedan por debajo del botalón.** Para que no toquen el suelo al despegar y aterrizar, el tren
   tendría que ser más largo y más pesado, justo en un avión que ya tiene poca holgura de hélice (§3).
2. **No aporta una ventaja significativa**: necesita la misma superficie (0,34 m² a unos 42°) y no ahorra nada.
3. **Más complejidad**: mezclador en ArduPilot (`VTAIL_OUTPUT`), bisagras y ángulos más difíciles en foam,
   y control acoplado en cabeceo y guiñada.
4. **La protección de la hélice** que daba la V ya la cubre la **holgura de 103 mm** del tren y el límite de
   cabeceo (§3); la aleta ventral de 100 × 100 mm se descartó porque no llega a protegerla.

Solo se reabriría si cambian estos criterios (por ejemplo, un tren ya definido con holgura de sobra).

### Forma del empenaje vertical
El informe dibujaba un rectángulo de 250 × 600 mm. En el modelo (0,15 m², igual) es un **trapecio** de altura
0,40 m, cuerda 0,46 → 0,29 m y barrido del borde de ataque de 28°: una altura de 0,60 m sobre un ala de 3 m
(20 % de la envergadura) era desproporcionada. Con los brazos geométricos de cola (centro aerodinámico al CG)
quedan **V_H = 0,39** y **V_V = 0,030**, ambos en rango. Detalle y holguras con la hélice en
[9.2c](construccion/9.2c-modelo-openvsp.md).

## 5. Diedro del ala (decidido: 3° por semiala)

El informe monta el ala recta (diedro 0°) y la discrepancia [S10](discrepancias-y-pendientes.md) recomendaba
2–3° por semiala. Se decide **3° por semiala (6° en total)**. Las cifras salen de
`python3 tools/perf_calc.py diseno`; la estabilidad de alabeo se estima con teoría de línea sustentadora
(Cl_β = −CLα·Γ/4, ala rectangular, **±30 %**, sin efecto del fuselaje) y la pendiente CLα = 0,0846 /° del VLM
propio ([9.2b](construccion/9.2b-resultados-ala-vlm.md)), que es la más baja y por tanto la conservadora.

| Diedro por semiala | Cl_β (1/rad) | Más resistencia inducida | Autonomía a 45 km/h | Pérdida (CLmax 1,25) | Punta sobre la raíz | Cl_β / Cn_β |
|---:|---:|---:|---:|---:|---:|---:|
| 0° | 0 | — | 87,05 min | 35,68 km/h | 0 mm | 0 |
| 2° | −0,042 | +0,12 % | 87,00 min (−0,05) | 35,70 km/h | 52 mm | 0,70 |
| 2,5° | −0,053 | +0,19 % | 86,98 min (−0,07) | 35,71 km/h | 66 mm | 0,88 |
| **3°** | **−0,063** | **+0,27 %** | **86,94 min (−0,11)** | **35,73 km/h** | **79 mm** | **1,05** |
| 4° | −0,085 | +0,49 % | 86,86 min (−0,19) | 35,77 km/h | 105 mm | 1,40 |
| 5° | −0,106 | +0,77 % | 86,75 min (−0,30) | 35,82 km/h | 131 mm | 1,75 |

Cn_β del timón vertical con V_V = 0,030: 0,060 por rad (sin efecto del fuselaje).

**Por qué 3°:**

1. **Velocidad y rendimiento: el coste es despreciable.** A 3° se pierde el 0,27 % de la sustentación vertical y
   crece el 0,27 % la resistencia inducida: 0,11 minutos de 87 (0,12 %), +0,05 km/h de velocidad de pérdida y
   ninguna diferencia en la de crucero. El rendimiento no decide; decide la estabilidad.
2. **Estabilidad.** El ala va a media altura del fuselaje y sin barrido, así que todo el efecto de diedro viene de Γ. En la fase 1 no hay
   estabilización electrónica (solo emisora). Con 2° Cl_β = −0,042 es bajo para una incertidumbre de ±30 %; con 3° es
   −0,063, con margen.
3. **Por qué no más.** A 4–5° la relación Cl_β/Cn_β sube a 1,4–1,75 frente a un timón con V_V = 0,030: favorece el
   balanceo holandés (alabeo y guiñada acoplados), reduce la autoridad de los alerones y cuesta 0,2–0,3 minutos.
   Con 3° la relación es ≈ 1,05 (orientativa).
4. **Fase 2.** ArduPilot (FBWA) estabiliza el alabeo; el diedro no estorba y el avión sigue siendo estable si el modo
   falla o se pasa a manual.

**Consecuencias de construcción** ([9.3](construccion/9.3-ala.md)):

- Cada semiala sigue siendo **recta** (dos piezas de 750 mm unidas como antes); la punta queda **79 mm** por encima de
  la raíz. Solo cambia la **unión central**.
- El manguito recto de 150 mm (tubo Ø12 mm dentro de Ø14 mm, 75 mm por lado) deja una holgura de 1 mm por lado: cada
  tubo admite unos **1,5°** de desalineación, la mitad de los 3° necesarios. **No vale** para este diedro. Hace
  falta una unión angulada: por ejemplo una pieza impresa con dos alojamientos a 6° incluidos, o cortar las caras de raíz
  a 3° y reforzar con epoxi. Material, peso y diseño de esa unión **no están definidos** ([S10](discrepancias-y-pendientes.md)).
- Validar con el análisis de estabilidad (modos dinámicos) de XFLR5 con el avión completo y medir en los primeros vuelos.

## Qué hay que cambiar en el informe

| Dónde | Cambio |
|---|---|
| 2.1 Geometría | Añadir **incidencia del ala ≈ 4°** (la aleta ventral se descartó, §3) |
| 2.4 / 9.4b Tren | **Patas principales de 280 mm y de morro de ≈ 254 mm** (antes 180 y 200 mm) |
| 2.4 Tren | Holgura de hélice **≥ 70–100 mm** (no 50 mm) y cabeceo de rotación ≤ 5° |
| 9.2 Diseño | Fijar y comprobar la incidencia en XFLR5/OpenVSP. Geometría final del modelo en [9.2c](construccion/9.2c-modelo-openvsp.md) |
| 2.1 Empenaje vertical | Trapecio de 0,15 m² (altura 0,40 m, cuerda 0,46 → 0,29 m, barrido 28°) en lugar de 250 × 600 mm |
| 9.4 Fuselaje | Cuerpo fusiforme (150 × 120 mm máximo, cono de cola hasta 40 × 40 mm) con carena sobre el botalón; las cuadernas de cola cambian |
| 2.1 / 9.2 / 9.3 Ala | **Diedro de 3° por semiala** (el informe: 0°). La unión central del paso 6 de 9.3 cambia (§5) |
| 9.4b Tren / 9.9 Vuelos | Comprobar la holgura con el avión inclinado 5° (calzar la cola) |
| ArduPilot | `TKOFF_LVL_PITCH` = 5 y `TAKEOFF` de la misión a ≤ 5° (hecho) |

Estas incoherencias están registradas como [S9, S10 y D12](discrepancias-y-pendientes.md).
