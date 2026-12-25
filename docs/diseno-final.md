# Hoja de diseño (línea base)

> 🛑 **Calculado, no ensayado.** No vueles sin la [prueba de carga del ala](rediseno-tubos.md#6-antes-de-volar). No hay ficha de los tubos: ensáyalos uno a uno antes de pegarlos.

Medidas vigentes tras el [rediseño con los tubos comprados](rediseno-tubos.md), donde están las razones. Los números
salen de [`parametros.json`](../hardware/design/parametros.json) y se reproducen con `python3 tools/perf_calc.py`. Si otra
página dice otra cosa, **manda esta**. El modelo OpenVSP aún no recoge el rediseño.

![Plano](img/plano-rediseno.svg)

![Fuselaje](img/fuselaje.svg)

| Ala | Valor |
|---|---|
| Envergadura / cuerda / superficie | 3,00 m / 0,30 m / 0,90 m²; Clark Y; incidencia 4°; sin torsión ni barrido |
| Paneles | Central de 1,00 m, plano; dos exteriores de 1,00 m, desmontables, con 3,5° de diedro |
| Larguero central | 2 tubos 12/10 × 1000 superpuestos, centros a 20 mm, a 84 mm del borde de ataque; alma de abedul 8 × 8 mm |
| Larguero exterior | 1 tubo 12/10 × 1000 por lado, de y = 0,32 a 1,32 m, a unos 100 mm del borde de ataque; varilla de fibra de vidrio Ø10 de y = 0,40 a 0,70 m |
| Unión | Vaina 16/14 × 180 mm por lado, de y = 0,32 a 0,50 m, entre dos costillas de contrachapado de 3 mm |
| Alerones | 75 × 670 mm, de y = 0,75 a 1,42 m; 20° arriba / 12° abajo |

| Fuselaje y cola | Valor |
|---|---|
| Longitud | 1,40 m, de x = −0,45 a +0,95 m (x = 0 en el borde de ataque del ala) |
| Sección máxima | 160 × 190 mm, de z = +60 a −130 mm, entre x = −0,06 y +0,15 m; esquinas de 30 mm |
| Forma | Morro elíptico y cola continua: [tabla de cuadernas](rediseno-tubos.md#2-fuselaje-forma-continua-ala-encastrada-y-tolva-dentro) |
| Ala | Hundida 12 mm en el techo, con acuerdos de foam lijado |
| Botalón | Tubo 16/14 × 620 mm, de x = 0,33 a 0,95 m (120 mm dentro de la caja) |
| Tolva | 360 × 130 × 125 mm, de x = −0,10 a +0,26 m; disco Ø124 con 6 celdas Ø32 × 28 mm |
| Horizontal | 0,60 × 0,32 m, borde de ataque en x = 0,55 m, incidencia 0°; elevador 2 × 255 × 100 mm, ± 20° |
| Vertical | Trapecio de 0,40 m de alto, cuerda 0,46 → 0,29 m, barrido 28°, raíz en x = 0,42 m; timón al 35 %, ± 25° |
| Refuerzo de la cola | 2 varillas de fibra de vidrio de 4 mm por superficie |

| Tren y propulsión | Valor |
|---|---|
| Carenado | Perfil de gota de 20 × 6 mm en los alambres principales y de morro |
| Principal | Arco de acero de 5 mm en la panza, x = +0,15 m, vía 0,50 m, ruedas de 85 mm |
| Morro | Alambre de 4 mm, x = −0,40 m, rueda de 60 mm |
| Eje de la hélice al suelo | 331 mm; holgura de la hélice 103 mm |
| Motor / hélice | BR4114 400 KV / 18 × 5,5, pusher |
| Batería | Li-ion 6S2P 9 Ah, centro en x = −0,186 m; pack 6S1P opcional en x = +0,08 m |

| Masas y prestaciones (±25 %) | Siembra | Larga distancia |
|---|---:|---:|
| Bolas | 300 (3,0 kg) | 250 (2,5 kg) |
| Vacío / despegue (máximo 7,5 kg) | 4,24 / 7,24 kg | 4,67 / 7,17 kg |
| CG | 27 % MAC, lleno o vacío (objetivo 25–30 %) | igual |
| Autonomía a 45 / 48 / 50 km/h | 81 / 76 / 72 min | 123 / 114 / 108 min |
| Pérdida (CLmax 1,33) | 35,4 km/h | 35,3 km/h |
| Crucero | 47–52 km/h | igual |
