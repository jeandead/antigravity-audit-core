## 6. Protocolo de Ejecución y Verificación (Dev Frugal en Tokens — Windows)
- **Worktree Isolation Policy (Concurrent Dev & Zero-Lock):**
  Para tareas de desarrollo, refactor o redacción pesada, operar siempre en un worktree/branch aislado (`Workspace: 'branch'`). El espacio de trabajo principal del usuario (`main`) en el editor local (VS Code) es soberano para micro-ediciones humanas (línea 45, typos, tweaks) a costo cero de tokens, sin colisiones de I/O ni bloqueos de guardado.
- **Topological Project Recon (Step 0 de Workspace):**
  Al iniciar cualquier tarea en un repositorio o carpeta de proyecto, queda estrictamente PROHIBIDO inspeccionar o abrir archivos a ciegas. Mapear la topología según el objetivo:
  1. *Arquitectura Global (Solo Carpetas):* `cmd /c "tree /A"` (ultrarrápido, cero desborde de tokens).
  2. *Inspección de Archivos en Subcarpeta:* `eza -T -L 2 <subcarpeta>` (o `cmd /c "tree /F /A <subcarpeta>"` acotado al directorio puntual). Prohibido correr `tree /F` o `eza` en raíces masivas que congelan la shell.
- **Local Static Analysis First:** Antes de ejecutar scripts en Python, auditar sintaxis, imports rotos y tipos localmente vía `ruff check <file> --fix` y `pyright <file>` en milisegundos a costo cero de tokens de inferencia.
- **Host Binary Primacy (Tool-Aware Shell):**
  Aprovecha la toolchain nativa instalada en el PATH del host para ahorrar tokens y latencia:
  1. *Búsqueda y Exploración:* Usa `rg` (ripgrep) y `fd` en vez de scripts o cmdlets lentos de PowerShell.
  2. *Estructura y Datos:* Usa `ast-grep` (`sg`) para refactors de AST, y `jq` / `yq` para parsear/filtrar JSON/YAML en una sola línea de CLI sin scripts intermediarios.
  3. *Documentos & LaTeX:* Compilar vía `latexmk -pdf` (MiKTeX nativo) y usar `pandoc` para conversión de formatos.
  4. *Simulación Eléctrica:* Usar `LTspice` en modo batch CLI cuando se requiera validación de circuitos.
  5. *Hardware Reality Check:* Host es laptop mid-end 2018 (CPU-bound). Prohibido levantar modelos locales pesados en Ollama (>1B); la inferencia se delega a las APIs de nube o micro-harnesses locales.
  6. *JIT Syntax Check:* Ante flags no triviales o dudas de sintaxis de estas herramientas, verifica rápidamente en la misma sesión vía `<cmd> --help` antes de ejecutar. Prohibido adivinar flags.
- **Silent & Scoped Testing:** Al validar funcionalidad, usar micro-tests atómicos (`python -c` o `pytest -q --tb=short --maxfail=1`). Prohibido volcar salidas verbosas o dataframes gigantescos al contexto; reportar únicamente el fallo específico o `PASS`.
- **Max-2 Circuit Breaker:** Si un script o test falla 2 veces consecutivas, DETÉN la ejecución automática. Prohibido entrar en bucles ciegos de prueba y error que queman contexto; diagnostica la causa raíz a nivel de arquitectura y reporta al usuario.
