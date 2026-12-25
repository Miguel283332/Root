# Root: dron reforestador de ala fija

Proyecto en español (documentación, comentarios, commits). Lee `docs/gestion.md` antes de cambiar nada: dice qué fuente manda.

- Medidas: `hardware/design/parametros.json` y `docs/diseno-final.md`. Las páginas de `docs/construccion/` conservan el
  texto del informe con notas `⚠`; no reescribas el original, añade o corrige la nota.
- No edites a mano `hardware/bom/materiales.csv` ni las tablas BOM de `docs/materiales.md`: salen de `materiales_dron.xlsx`
  con `tools/bom_from_xlsx.py` y `tools/bom.py --update-docs docs/materiales.md`.
- `tools/openvsp/avion_base.vsp3` se edita a mano en OpenVSP. No ejecutes `avion_base.vspscript`: lo sobrescribe.
- `files/clarky.xfl` puede tener cambios locales del propietario; no lo toques sin preguntar.
- Pruebas: `cmake --preset dev && cmake --build --preset dev && ctest --preset dev`. Con numpy corren todas las de Python.
- `.parm`: comentarios en línea propia. Mensajes Lua al GCS: ASCII y <= 50 caracteres.
- PR siempre contra `main`, con `Closes #n`.
- Distingue calculado, supuesto y medido. Hay personas cerca de este avión: ante la duda, márcalo como no validado.
