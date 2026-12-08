# Modelo OpenVSP del dron (guía 9.2, paso 5)

El modelo es **`avion_base.vsp3`** y **se ha editado a mano en la interfaz de OpenVSP**: ese archivo es la fuente
de verdad. La documentación completa (geometría, cambios, mediciones y pendientes) está en
[`docs/construccion/9.2c-modelo-openvsp.md`](../../docs/construccion/9.2c-modelo-openvsp.md).

## Ficheros

| Fichero | Qué hace |
|---|---|
| `avion_base.vsp3` | El modelo. Se abre con `vsp.exe` y se guarda desde la interfaz |
| `verificar_stl.vspscript` | Lee `avion_base.vsp3` y exporta `avion_check.stl` para medirlo. **No modifica el modelo** |
| `solo_fuselaje.vspscript` | Igual, pero borra del modelo en memoria el ala y los empenajes y exporta `fuselaje_check.stl` |
| `avion_base.vspscript` | **Primer borrador, desactualizado.** Si se ejecuta, **sobrescribe `avion_base.vsp3`** y se pierden las secciones del fuselaje, el vertical trapezoidal y la incidencia |

Los STL generados son temporales: bórralos después de medir.

## Qué contiene el modelo (resumen)

- Ala 3000 × 300 mm, Clark Y, barrido 0°, diedro 3° por semiala (medido 3,1°), incidencia 4° constante (*Incidence* = 4 en *Plan* y *Twist* = 4 en la sección de la punta).
- Empenaje horizontal 600 × 320 mm, borde de ataque en x = 0,55 m.
- Empenaje vertical trapezoidal: altura 0,40 m, cuerda 0,46 → 0,29 m, barrido 28°, raíz en x = 0,42 m.
- Fuselaje fusiforme de 1,40 m, de x = −0,45 a +0,95 m, 7 secciones elípticas (máximo 150 × 120 mm, final 40 × 40 mm).
- Los ángulos de tangente de la última sección del fuselaje están a 0° (pestaña Skinning): sin eso había un hinchazón de 89 × 86 mm en x = +0,85 m. La sección 6 debe medir 40 × 40 mm, no 0.
- El cono de cola usa las secciones 4 y 5 de 122 × 103 y 72 × 67 mm: baja de forma continua y llega redondo (40 × 40 mm). Medido en el STL; ver 9.2c, apartado 5.

## Cómo medir el modelo guardado

Guarda en OpenVSP (Ctrl+S) y ejecuta desde esta carpeta:

```powershell
& "C:\Users\migue\Downloads\OpenVSP-3.56.0-win64-Python3.11\OpenVSP-3.56.0-win64\vspscript.exe" -script verificar_stl.vspscript
```

Después se lee `avion_check.stl` (ASCII) y se miden las posiciones y tamaños con Python. Las mediciones hechas están en el §5 de la documentación 9.2c.

## Lo que OpenVSP no deja hacer por script (según lo probado)

- Fijar el ancho y el alto de las secciones del fuselaje con `SetParmVal`: los nombres de grupo `XSec_1` y `XSec_2` no se encuentran. Se ajustan en la interfaz.
- Importar el perfil del ala desde archivo: se hace en la pestaña *Airfoil*, tipo `AF_FILE`.
