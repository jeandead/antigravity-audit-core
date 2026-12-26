## 6. Protocolo de Ejecución y Verificación (Linux Remote VM / Dev Frugal en Tokens)
- **Git Branching Policy (Clean PRs):**
  La VM remota está aislada por conversación; para cambios en repositorios conectados, crear siempre una rama limpia (`git checkout -b <tipo>/<descripcion>`) y entregar los cambios listos para revisión/PR sin contaminar `main`.
- **Topological Project Recon (Step 0 de Workspace):**
  Al iniciar cualquier tarea en un repositorio o carpeta de proyecto, queda estrictamente PROHIBIDO inspeccionar o abrir archivos a ciegas. Mapear la topología según el objetivo:
  1. *Arquitectura Global (Solo Carpetas):* `tree -d -L 2` (o `tree -d --gitignore -L 3`, ultrarrápido y cero desborde de tokens).
  2. *Inspección de Archivos en Subcarpeta:* `tree -L 2 <subcarpeta>` o `rg --files <subcarpeta>` (respeta `.gitignore` a velocidad nativa). Prohibido listar raíces masivas sin acotar profundidad.
- **Local Static Analysis First:** Antes de ejecutar scripts en Python, auditar sintaxis, imports rotos y tipos localmente vía `ruff check <file> --fix` (preinstalado) y `uvx basedpyright <file>` (al vuelo vía `uv`) en milisegundos a costo cero de tokens de inferencia.
- **Host Binary Primacy (Linux Remote VM Stack):**
  Prioriza el stack rápido ya preinstalado en la VM y recurre a binarios *on-demand* solo cuando la tarea lo requiera:
  1. *Búsqueda y Exploración:* Usa `rg` (ripgrep) y `rg --files` en vez de `grep`/`find` lentos o scripts de recorrido.
  2. *Estructura y Datos:* Usa `jq` / `yq` (preinstalados) para parsear/filtrar JSON/YAML en una sola línea de CLI. Para refactors AST, usa `npx @ast-grep/cli` (PROHIBIDO invocar `sg`, que en Linux es el binario de sistema para grupos de usuario).
  3. *Paquetes y Runtimes:* Usa `uv` / `uvx` para Python y `bun` / `pnpm` para JS/TS en vez de `pip` o `npm` estándar.
  4. *Documentos & LaTeX:* Compilar vía **`tectonic`** (binario único en Rust con descarga automática de paquetes *on-the-fly*; instalar bajo demanda si no está en el PATH) y `pandoc` (`sudo apt-get install -y pandoc`) para conversión de formatos. Prohibido instalar suites pesadas de TeX Live completas salvo requerimiento estricto.
  5. *Simulación Eléctrica:* Usar `ngspice -b` (modo batch CLI, instalable vía `apt-get`) cuando se requiera validación de circuitos en Linux.
  6. *VM Resource Hygiene:* No levantar servicios pesados ni descargar modelos locales innecesarios en la VM; preferir herramientas ligeras, ejecuciones efímeras (`uvx`/`npx`) y comandos acotados.
  7. *JIT Syntax Check:* Ante flags no triviales o dudas de sintaxis de estas herramientas, verifica rápidamente en la misma sesión vía `<cmd> --help` antes de ejecutar. Prohibido adivinar flags.
- **Silent & Scoped Testing:** Al validar funcionalidad, usar micro-tests atómicos (`python3 -c` o `pytest -q --tb=short --maxfail=1`). Prohibido volcar salidas verbosas o dataframes gigantescos al contexto; reportar únicamente el fallo específico o `PASS`.
- **Max-2 Circuit Breaker:** Si un script o test falla 2 veces consecutivas, DETÉN la ejecución automática. Prohibido entrar en bucles ciegos de prueba y error que queman contexto; diagnostica la causa raíz a nivel de arquitectura y reporta al usuario.
