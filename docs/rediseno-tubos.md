# Rediseño con los tubos ya comprados

**Qué se pedía:** usar los tubos encargados (4 de 12 × 10 × 1000 mm y 1 de 16 × 14 × 1000 mm), evitar las tiras de carbono,
aligerar y mejorar autonomía y carga útil. **Todo lo de esta página está calculado o supuesto; nada está medido.**
Las cifras salen de `python3 tools/perf_calc.py configuraciones | estructura | masas | diseno | estabilidad`
y de `python3 tools/fuselaje.py`.

![Plano del rediseño](img/plano-rediseno.svg)

## Resultado

| | Diseño anterior, con masas y resistencia realistas¹ | Siembra | Larga distancia |
|---|---:|---:|---:|
| Carga de bolas | 2,5 kg | **3,0 kg** | 2,5 kg |
| Peso vacío, con batería | 5,4 kg | **4,2 kg** | 4,7 kg |
| Peso al despegue | 7,9 kg (máximo: 7,5) | 7,2 kg | 7,2 kg |
| Autonomía a 48 km/h | 54 min | **76 min** | **114 min** |
| Tensión máxima del larguero a 3 g | Necesitaba tiras de carbono | 231 MPa | menor |

¹ El documento anterior decía 87 min a 45 km/h, pero sin contar la tolva colgada fuera ni varias masas. Con el mismo
modelo, el rediseño da 81 y 123 min a 45 km/h. Error esperable: ±25 %. A 7,9 kg y CD0 0,048 (estimado).

## 1. Ala: tres paneles y ninguna unión en el centro

El tubo solo fallaba porque la unión estaba en el centro, donde la flexión es máxima, y había un tubo por sección.

| Tramo | Tubos | Tensión a 3 g | Reserva² |
|---|---|---:|---:|
| Panel central, 1 m, plano | 2 tubos 12/10 enteros, **uno sobre otro**, centros a 20 mm, con alma de contrachapado de abedul 8 × 8 mm entre ellos | 135 MPa | 3,0 |
| Unión, a 0,50 m del centro | Vaina de 180 mm del tubo 16/14 | 180 MPa | 2,2 |
| Paneles exteriores, 1 m, **desmontables** | 1 tubo 12/10 entero, con una varilla de fibra de vidrio de 10 × 300 mm dentro, en la zona de la unión (lijada hasta que entre) | 231 MPa | 1,73 |

² Frente a 400 MPa **supuestos**, a propósito bajos porque no hay ficha de los tubos comprados. Un tubo equivalente ([Easy Composites 12 × 10](https://www.easycomposites.eu/12mm-10mm-woven-finish-carbon-fibre-tube))
declara 64 GPa y 650 MPa a tracción, sin dato a compresión. Lo que decide es el
ensayo de cada tubo (§6), no este valor.

- La punta sube 8 cm a 1 g (antes, unos 35) y 24 cm a 3 g.
- **Los cuatro tubos 12/10 no se cortan.** El de 16/14 se corta en 620 mm (botalón) y 2 × 180 mm (vainas): 980 mm.
- Los paneles exteriores llevan 3,5° de diedro, que equivalen a los 3° por semiala de antes. La punta queda a 61 mm.
- La vaina da el ángulo: va inclinada 3,5° entre dos costillas de contrachapado de 3 mm separadas 170 mm. Sube 11 mm
  de un extremo a otro y cabe en los 35 mm de espesor del perfil. Cada costilla recibe 176 N a 3 g.
- Entre el tubo de 12 y la vaina de 14 queda 1 mm por lado: se rellena con dos casquillos pegados **al tubo**.
- Cada panel exterior se fija con un tornillo M3 que cruza vaina y tubo **cerca del extremo interior**, donde casi no hay
  flexión, y un pasador de 4 mm al 70 % de la cuerda para que no gire.
- Los últimos 180 mm de cada punta son solo de foam: ahí la flexión a 3 g es de 1 N·m.
- El ala pesa 1,15 kg. Los 0,80 kg del informe no cubrían ni el foam y los tubos.

## 2. Fuselaje: forma continua, ala encastrada y tolva dentro

![Plano del fuselaje](img/fuselaje.svg)

- **Morro** elíptico y redondeado, en lugar de la punta recortada con planos rectos.
- **Panza** con el máximo solo bajo el disco. Después sube en curva y sin esquinas.
- **Cola** que se cierra poco a poco: 4° el techo, 10° la panza y 6° los costados. Por encima de unos 12° el aire suele despegarse.
- **Sección** máxima de 160 × 190 mm, con esquinas de 30 mm de radio que crecen hacia la cola hasta hacerla redonda.
- **Ala** hundida 12 mm en el techo, con el hueco cubierto por acuerdos de foam lijado. Va con 4 tornillos de nailon M6 y
  el larguero no cruza la tolva.

Cuadernas, en mm exteriores. x = 0 es el borde de ataque del ala y z = 0 el eje del botalón (`python3 tools/fuselaje.py`):

| x | Techo (z) | Panza (z) | Ancho | Alto | Radio de esquina |
|---:|---:|---:|---:|---:|---:|
| −430 | −5 | −65 | 51 | 60 | 25 |
| −400 | +12 | −82 | 78 | 93 | 35 |
| −350 | +29 | −99 | 107 | 127 | 38 |
| −250 | +48 | −118 | 140 | 166 | 35 |
| −120 | +59 | −129 | 158 | 188 | 31 |
| 0 | +60 | −130 | 160 | 190 | 30 |
| +150 | +60 | −130 | 160 | 190 | 30 |
| +300 | +60 | −123 | 159 | 183 | 31 |
| +330 | +59 | −120 | 157 | 179 | 31 |
| +450 | +54 | −103 | 142 | 158 | 36 |
| +600 | +44 | −78 | 112 | 123 | 40 |
| +750 | +34 | −53 | 81 | 87 | 37 |
| +900 | +23 | −28 | 50 | 52 | 25 |
| +950 | +20 | −20 | 40 | 40 | 20 |

**Cómo se hace.** El morro, hasta x = −0,25 m, se talla en bloque de foam y se vacía. El centro es una caja de foam de
10 mm con listones triangulares por dentro de las esquinas, que luego se lijan a su radio. El cono de cola se forra con
tiras de foam de 5 mm sobre las cuadernas. Se lija con plantillas de la tabla: los escalones cuestan más que un
error de 2 mm en la forma.

**Interior.**

- Tolva de 360 × 130 × 125 mm con el suelo a 30°: 4,8 L, unas 302 bolas de **26 mm y 10 g**. Con bolas de 30 mm solo caben unas 200.
- El tambor es un **disco tumbado** de Ø124 mm con 6 celdas de Ø32 × 28 mm. El programa no cambia: 60° por pulso.
- **Va justo:** quedan 2 mm por lado entre la tolva y la pared, 4 mm en el disco y 3 mm en la electrónica. Haz antes una maqueta de cartón
  de la cuaderna x = +80 mm. Las medidas de batería y electrónica son supuestas.
- El botalón entra 120 mm en el fuselaje, entre dos cuadernas. Antes no quedaba tubo para empotrarlo.

**Cuánto aporta** (calculado, a 48 km/h):

| Cambio | CD0 | Siembra | Larga distancia |
|---|---:|---:|---:|
| Forma anterior | 0,0320 | 69 min | 104 min |
| Solo la forma nueva | 0,0308 | 70 min | 106 min |
| Además, tren carenado y ala encastrada con acuerdos | 0,0272 | **76 min** | **114 min** |

La forma por sí sola aporta poco. **Lo que más se nota es carenar los alambres del tren:** un alambre redondo frena
mucho más que un perfil del mismo grosor.

## 3. Tren

- El tren principal es un arco de alambre de acero (cuerda de piano) de 5 mm atornillado a la panza, en x = +0,15 m, con vía de 0,50 m. El de
  morro es de 4 mm, en x = −0,40 m. Ya no se cuelga nada del foam del ala.
- Parado, vuelca hacia atrás a 11,9°, y la hélice toca a 7,2°: **ya no puede caer solo sobre la hélice**. Antes volcaba a 6,9°.
- Los alambres llevan un **carenado** de foam o balsa de 20 × 6 mm con forma de gota, forrado y pegado solo por un lado para que
  el alambre pueda flexar. Es el cambio que más autonomía da (§2).
- La holgura de 103 mm es con el tren sin flexar. El peso la reduce unos 12 mm (estimado).
- El elevador levanta el morro a 12 m/s con un margen de 1,3.

## 4. Dónde se ahorra peso

| Cambio | Ahorro estimado |
|---|---:|
| Batería Li-ion 6S2P 21700 de 9 Ah (0,87 kg) en vez de LiPo de 10 Ah (1,5 kg) | 0,63 kg |
| Tolva formada por el propio fuselaje, solo el disco impreso | 0,30 kg |
| 4 servos ligeros en alerones y cola (17 g; 25 g con cable y herrajes), en vez de 60 g | 0,14 kg |
| Sin tiras de carbono ni pieza central de PETG | 0,14 kg |

**La batería es la que más aporta.** Referencia: [Flywoo 6S2P con celdas Molicel P45B](https://www.unmannedtechshop.co.uk/products/flywoo-explorer-molicell-p45b-21700-6s2p-9000mah-lionpack-battery),
860,7 g. Cada celda admite [45 A continuos](https://www.imrbatteries.com/content/molicel_p45b.pdf), 90 A en 2P, pero el vendedor
anuncia 45 A para el pack y el motor pide 56–59 A a gas pleno. Por eso **ArduPilot limita el gas al 80 %** (unos 42 A,
estimados). Quedan 4,8 kgf de empuje y una carrera de despegue de unos 23 m. En vuelo manual el firmware ya limita al 70 %.
Solo se sube si en banco la batería aguanta sin calentarse.

Para larga distancia se añade un [pack 6S1P](https://www.flywoo.net/products/flywoo-explorer-molicell-p45b-21700-6s1p-4500mah-lionpack-battery)
(433,7 g) en paralelo, colgado bajo el ala en el CG, y se cargan 250 bolas. Conecta los packs **solo con la misma tensión**.

## 5. Estabilidad

CG a 80 mm (27 % de la cuerda), lleno o vacío. Margen estático del 10,6 %. El cálculo anterior daba 12 % porque
infravaloraba el fuselaje diez veces. Cola y mandos no cambian de tamaño; el vertical y el horizontal, de foam de 5 mm, llevan
dos varillas de fibra de vidrio de 4 mm cada uno.

## 6. Antes de volar

1. **Ensayar cada tubo de 12 × 10 antes de pegar nada.** Sustituye a la ficha. Apóyalo en dos soportes separados 0,90 m y cuelga del
   centro, con una cinta ancha, 12,5 kg (por ejemplo, garrafas de agua) a pocos centímetros del suelo. Añade el peso poco a poco, con gafas, durante 1 minuto.
   Eso exige al tubo 314 MPa, un 36 % más que el vuelo a 3 g. Hazlo dos veces, girando el tubo 90°.
   - **Vale** si no cruje, vuelve recto y baja unos 55 mm en el centro.
   - **Si baja más de 70 mm**, es más flexible de lo supuesto: anótalo, porque hay que recalcular la flecha del ala.
   - **Si cruje o se rompe**, no uses ninguno de los cuatro.
2. Pesar tubos y foam al recibirlos y corregir `parametros.json`.
3. **Prueba de carga del ala** montada, del revés y apoyada por el centro, con sacos repartidos por toda la envergadura:
   8 kg (1,5 g), 14 kg (2,5 g) y 17 kg (3 g). La punta debe bajar unos 12, 20 y 24 cm y volver a su sitio.
4. Probar el disco en seco: 100 pulsos, 100 bolas, sin atascos.
5. Medir en banco empuje, consumo y temperatura de la batería.
6. Actualizar el modelo OpenVSP y confirmar la estabilidad en XFLR5: el `.vsp3` conserva la geometría anterior.

## 7. Cambios en la compra

Ya están en el [Excel](../hardware/bom/materiales_dron.xlsx) y en [Materiales](materiales.md). Total: **888,32 €**, antes 921,46 €.
Descontando los tubos ya encargados (unos 144 € estimados), quedan unos 744 €; de ellos, unos 532 € para la fase 1.

| Pieza | Cambio |
|---|---|
| Batería | Li-ion 6S2P de 9 Ah en lugar de la LiPo; el pack 6S1P es opcional y no suma en el total |
| Servos | 4 Emax ES3054 (17 g, 3,5 kg·cm) y uno de 20 kg para el tambor. **Los Emax admiten 6 V como máximo** |
| Foam | De 40 mm, 2 planchas en vez de 4; de 10 mm, 3 en vez de 6; de 5 mm, 2 en vez de 1 |
| Tren | Alambre de acero de 5 y 4 mm en lugar del kit y del perfil de aluminio |
| Nuevo | Contrachapado de 3 y 8 mm, varillas de fibra de vidrio de 10 y 4 mm, tornillos de nailon M6 |
| Epoxi | Lento, de 30 min o más |

Los envíos no están incluidos. El cargador tampoco: tiene que ser 6S y con modo Li-ion.
