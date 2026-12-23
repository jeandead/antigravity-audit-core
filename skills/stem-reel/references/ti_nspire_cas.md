# Referencia Condicional: TI-Nspire™ CX CAS (Uso en Ramos Permitidos)

Leer este archivo **únicamente** cuando el usuario indique que el ramo permite usar TI-Nspire CX CAS.
Fuente: *TI-Nspire™ CX CAS Reference Guide* y *Introduction to TI-Nspire™ Technology Program Editor*.

---

## 1. Trampas Críticas (Gotchas de Manual)

1. **`Local` prohibido en cálculo simbólico CAS** *(Program Editor, pág. 18)*:
   - `Func` y `Prgm` **no pueden** usar variables declaradas como `Local` para operaciones simbólicas sin valor asignado.
   - Usar nombres globales de 2+ caracteres + `DelVar var` al inicio si el programa requiere variables simbólicas, o pasar parámetros directamente sin almacenarlos en `Local`.
2. **Prohibida multiplicación implícita con paréntesis** *(Reference Guide, pág. 262 / Error 440, pág. 269)*:
   - `a(b+c)` se interpreta como llamada a la función `a()` y tira `Invalid implied multiply` o ejecuta una función errónea. Escribir siempre `a*(b+c)`.
3. **`Func` vs `Prgm`** *(Program Editor, pág. 18)*:
   - `Func ... Return val ... EndFunc`: retorna valor, se puede usar dentro de expresiones y gráficos, pero **no** modifica variables globales ni admite `Request`/`RequestStr`/`Text`/`DispAt`.
   - `Prgm ... EndPrgm`: permite I/O (`Request`, `Disp`, `Text`) y modifica globales, pero **no** retorna valor en expresiones.
4. **Convención de Coordenadas Esféricas TI vs Física/ISO** *(Reference Guide, pág. 180–181)*:
   - `►Sphere` entrega $[\rho\;\angle\theta\;\angle\phi]$ donde $\theta$ es el ángulo **azimutal en el plano $XY$** (desde $+X$) y $\phi$ es el **polar desde $+Z$** — exactamente **al revés** de la convención física/ISO estándar $(r, \theta, \phi)$.
5. **Variables complejas no definidas** *(Reference Guide, pág. 236)*:
   - Sin sufijo `_`, toda variable no definida se asume **real**. Usar `z_` si necesitas que `cSolve()` / `cZeros()` / `real()` / `imag()` la traten como compleja.

---

## 2. Cheat Sheet 80/20 para Ingeniería (Sintaxis + Atajos Desktop)

| Categoría | Comando / Atajo | Qué hace / Ejemplo |
| :--- | :--- | :--- |
| **Atajos teclado** | `=:`, `@i`, `@e`, `@t`, `@r`, `@d`, `@<`, `@>` | `→`, $i$, $e$, transpuesta $^T$, radian, grado, $\angle$, operador `►`. |
| **Álgebra / Frac. parciales** | `expand(Expr, Var)` | Para expresiones racionales hace **fracciones parciales** (clave en Laplace inverso). |
| **Sistemas / Raíces** | `cSolve(Eqn, Var)` / `cZeros(Poly, Var)` | Resuelve raíces complejas (polos/ceros). Para sistemas lineales: `simult(A, b)` o `linSolve(...)`. |
| **Restricción / Evaluación** | `Expr \| x=val` (`\|` = *with*) | Sustituye valores o restringe dominio (`solve(tan(x)=1/x, x) \| x>0 and x<1`). |
| **Cálculo / EDOs** | `d(Expr, Var, Ord)` / `∫(Expr, Var, a, b)` | Derivada (`derivative(...)`) e integral (`integral(...)`); `nInt()` para numérica. |
| **EDO 1º y 2º orden** | `deSolve(y''+2*y'+y=x^2 and y(0)=1 and y'(0)=0, x, y)` | Usar comilla simple `'`/`''` **solo** dentro de `deSolve()`. |
| **Polinomios / Matrices** | `charPoly(A, s)` / `eigVl(A)` / `eigVc(A)` / `rref(M)` | Polinomio característico $\det(sI - A)$, autovalores, autovectores y escalonada reducida. |
| **Vectores / Fasores** | `dotP(u,v)` / `crossP(u,v)` / `unitV(v)` | Producto punto, cruz (dim 2 o 3) y vector unitario. |
| **Conversión fasorial/coord.** | `(3+4*@i)@>Polar` / `[x,y,z]@>Cylind` / `@>Sphere` / `@>Rect` | Operador de display al final de la línea (no cambia `Ans`). En polares con ángulo usar paréntesis: `(10@<(pi/4))`. |

---

## 3. Índice Rápido al *TI-Nspire™ CX CAS Reference Guide* (290 págs)

Regla exacta verificada: **`Página_PDF = Página_Impresa + 4`**.
Si se dispone del PDF en disco, extraer **solo** 1–3 páginas con `scripts/pdf_router.py slice <pdf> <p1> <p2> <out.pdf>` antes de leer con Visión Nativa:

| Sección / Tema | Pág. Impresa | **Pág. PDF** |
| :--- | :--- | :--- |
| Plantillas visuales (fracción, sistema, matriz, $\Sigma$, $\frac{d}{dx}$, $\int$, $\lim$) | 1–7 | **5–11** |
| `cFactor`, `charPoly`, `cPolyRoots`, `crossP`, `cSolve`, `cZeros` | 22–45 | **26–49** |
| `deSolve`, `det`, `diag`, `dotP`, `eigVc`, `eigVl`, `euler`, `expand` | 50–67 | **54–71** |
| `factor`, `impDif`, `linSolve`, `LU`, `nDerivative`, `nInt`, `nSolve` | 69–128 | **73–132** |
| `►Polar`, `polyCoeffs`, `polyRoots`, `propFrac`, `QR`, `►Rect`, `rref` | 133–157 | **137–161** |
| `series`, `simult`, `solve`, `►Sphere`, `subMat`, `T` (transpose), `taylor` | 162–187 | **166–191** |
| `unitV`, `when`, `zeros` | 198–205 | **202–209** |
| Símbolos (`_`, `\|`, `→`, `:=`, `∠`, `°`, `r`, `∫`, `d`) | 211–237 | **215–241** |
| Comandos gráficos CX II (`Draw*`, `Fill*`, `SetWindow`) | 238–252 | **242–256** |
| Atajos teclado (`@`), jerarquía EOS™ y constantes físicas (`_c`, `_µ0`, `_ε0`) | 255–262 | **259–266** |
| Códigos de error y advertencia | 263–272 | **267–276** |
| Índice alfabético completo | 274–286 | **278–290** |


---

## 4. Filosofía de Código: Funciones Atómicas y Componibles (Prohibidas las Cajas Negras Monolíticas)

Cuando el usuario confirme que usa **TI-Nspire CX CAS**:

1. **PROHIBIDO crear programas monolíticos** de 6–10 argumentos tipo `megaSolver(er1,mur1,sig1,er2,mur2,sig2,f,th1)` que escupen 8 resultados juntos y se rompen en cuanto el enunciado entrega un dato distinto o pide un problema inverso.
2. **Solo `Func` atómicas y componibles (máx. 2–4 argumentos, 1 transformación física/matemática cada una):**
   - Cada helper hace **una sola operación atómica** (ej. convertir parámetro, resolver 1 paso del flowchart, cambiar representación, evaluar una frontera).
   - Al ser `Func` (retornan valor, nunca `Prgm` opacos con puro `Disp`), el usuario puede **componerlas entre sí**, meterlas dentro de `solve(...)` / `cSolve(...)` para **problemas inversos**, y seguir el diagrama de flujo paso a paso sin perder el control.
3. **Siempre mostrar el comando directo sin funciones (Plan B en 1 línea):** Para cada paso del flowchart, indicar primero la expresión directa de calculadora (`solve`, `cSolve`, `simult`, `crossP`, `@>Polar`) por si el examen usa *Press-to-Test* y borra las bibliotecas.

---

## 5. Formato Obligatorio de Entrega (Copy-Paste Program Editor)

Cuando el usuario pida código TI-Basic (`Func`) para copiar y pegar en TI-Nspire, entregar **siempre** con esta estructura exacta:
1. **Encabezado:** `nombreFunc(arg1,arg2)` — Qué paso exacto del flujo acelera + Tipo: `Function`.
2. **Solo el cuerpo en una sola línea:** Omitir `Define ... = Func` / `EndFunc`, porque la plantilla del editor ya los crea. Separar todas las instrucciones con `:` en una única línea continua sin saltos `\n`.
3. **Máximo 1–4 líneas lógicas por función:** Si pasa de 5 líneas, dividir en 2 funciones atómicas más simples.

   Ejemplo de salida:
   **`par2ser(z1,z2)`** *(impedancia paralelo rápida, paso de reducción)* — Tipo: `Function`
   ```ti
   Return (z1*z2)/(z1+z2)
   ```