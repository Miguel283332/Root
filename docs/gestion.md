# Gestión del proyecto

Cómo se organiza el trabajo. Es corto a propósito: si algo no ayuda a construir el avión, sobra.

## Qué manda en cada caso

Cuando dos sitios digan cosas distintas, vale el de esta tabla.

| Pregunta | Fuente que manda |
|---|---|
| ¿Qué hay que hacer, en qué orden y en qué estado está? | [Issues](https://github.com/Miguel283332/Root/issues) e [hitos](https://github.com/Miguel283332/Root/milestones) de GitHub |
| ¿Qué medida tiene una pieza? | [Hoja de diseño](diseno-final.md); los números, en [`parametros.json`](../hardware/design/parametros.json) |
| ¿Por qué se decidió así? | [Decisiones de diseño](decisiones-de-diseno.md) |
| ¿Qué falla o está sin confirmar, con el detalle técnico? | [Discrepancias y pendientes](discrepancias-y-pendientes.md) (códigos S, C y D) |
| ¿Qué se compra? | [`materiales_dron.xlsx`](../hardware/bom/materiales_dron.xlsx) → CSV → [Materiales](materiales.md) |
| ¿Cómo se construye? | [Guía de construcción](construccion/README.md). Conserva el texto del informe; si choca con la hoja de diseño, **manda la hoja** |
| ¿Qué decía el informe original? | [`doc_ant/`](../doc_ant/) y [`fuentes/`](fuentes/) (no se editan) |

## Hitos

Cada hito tiene una puerta: no se pasa al siguiente hasta cumplirla.

| Hito | Puerta de salida |
|---|---|
| **M1 · Diseño congelado** | Larguero y unión central calculados, estabilidad confirmada en XFLR5, masas completas |
| **M2 · Compras** | Datos de cada pieza confirmados y presupuesto aceptado. **Nada estructural se compra antes de cerrar M1** |
| **M3 · Construcción** | Prueba de carga del ala superada; 10 pulsos = 10 bolas; CG en 25–30 % MAC |
| **M4 · Banco y vuelo manual** | 10 min de vuelo estable con carga completa a 45–50 km/h |
| **M5 · Vuelo autónomo** | Misión corta en AUTO sin incidencias, con la normativa resuelta |

## Etiquetas

`bloqueante` (impide avanzar) · `seguridad` · `decisión` (la toma el propietario) · `medir` (solo se cierra con hardware)
y el área: `estructura`, `aerodinámica`, `electrónica`, `software`, `compras`, `normativa`.

## Flujo de trabajo

1. Elegir un issue del hito activo, primero los `bloqueante`.
2. Rama desde `main`, cambio pequeño y PR **contra `main`** con `Closes #n`. No abrir PR contra otras ramas: así se quedó
   fuera de `main` el diedro de la PR #3.
3. Fusionar solo con el CI en verde. Si `main` se pone en rojo, arreglarlo es lo primero.
4. Si cambia una medida: `parametros.json` → `ctest` → hoja de diseño → página de construcción → lista de materiales.
