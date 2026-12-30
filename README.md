# Bisector Tree (BST) — Laboratorio Interactivo

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg?logo=python&logoColor=white)
![GUI](https://img.shields.io/badge/GUI-Tkinter-green.svg)
![Dependencies](https://img.shields.io/badge/Dependencies-None-brightgreen.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

Una aplicación interactiva de escritorio desarrollada en **Python** con **Tkinter** para visualizar, comprender y experimentar paso a paso con la estructura de datos espacial **Bisector Tree (BST)** y sus consultas por rango.

> *Ideal para estudiantes, docentes y entusiastas de los algoritmos geométricos y las estructuras de datos métricas.*

---

##  Características Principales

* **Visualización en Tiempo Real:** Plano cartesiano interactivo donde puedes **arrastrar el punto de consulta ($q$)** o **añadir nuevos puntos** al conjunto de datos con un solo clic.
* **Árbol Dinámico e Interactivo:** Representación gráfica del BST en la parte inferior. Al hacer clic en cualquier nodo, se resaltan sus pivotes, radios de cobertura y bisectriz en el plano.
* **Múltiples Métricas de Distancia:** Soporte para alternar dinámicamente entre tres métricas clásicas:
  * **Euclidiana ($L_2$):** $d(x,y) = \sqrt{(x_1 - y_1)^2 + (x_2 - y_2)^2}$
  * **Manhattan ($L_1$):** $d(x,y) = |x_1 - y_1| + |x_2 - y_2|$
  * **Chebyshev ($L_\infty$):** $d(x,y) = \max(|x_1 - y_1|, |x_2 - y_2|)$
* **Modo Paso a Paso y Reproducción Automática:** Traza detallada tanto de la **construcción** del árbol como de la **búsqueda por rango $(q, R)$**, con controles de reproducción/pausa.
* **Tablas de Análisis:**
  * *Evaluación de poda:* Muestra la desigualdad triangular aplicada en cada subárbol.
  * *Tabla de partición:* Detalla cómo se asignan los puntos a cada rama según su distancia a los pivotes $p_1$ y $p_2$.
* **Comparativa de Rendimiento:** Estadísticas en vivo comparando las evaluaciones de distancia del BST frente a la búsqueda por fuerza bruta (% de ahorro y número de podas).
* **Personalización Visual:** Incluye **Tema Oscuro / Claro** y selectores para mostrar u ocultar radios de cobertura, bisectriz y líneas de distancia.

---

## Requisitos e Instalación

Este proyecto **no requiere librerías externas**. Solo utiliza módulos de la biblioteca estándar de Python (`tkinter` y `ttk`).

1. **Clona el repositorio:**
   ```bash
   git clone https://github.com/sadness-as/bisector-tree.git
   cd bisector-tree
   ```

2. **Ejecuta la aplicación:**
   ```bash
   python bst_code.py
   ```

> **Nota para usuarios de Linux:** Si no tienes instalado `tkinter`, puedes añadirlo con:
> `sudo apt-get install python3-tk`

---

## Guía de Uso

1. **Mover consulta ($q$):** Selecciona el modo *"Mover consulta q"* y haz clic o arrastra sobre el plano para ver cómo cambian los resultados y las podas en tiempo real.
2. **Añadir puntos:** Cambia al modo *"Añadir punto"* y haz clic en cualquier parte del plano para reconstruir el BST dinámicamente.
3. **Ajustar el radio ($R$):** Usa el deslizador superior derecho para ampliar o reducir el área de búsqueda.
4. **Explorar el árbol:** Haz clic sobre cualquier rectángulo (nodo) del árbol inferior para inspeccionar su partición y sus radios de cobertura ($r_1, r_2$).
5. **Reproducir traza:** Ve a la pestaña *"Paso a paso"* y presiona **Reproducir / Pausa** para observar cómo el algoritmo recorre y poda el árbol.

---

## Fundamentos del Bisector Tree (BST)

El **Bisector Tree** es una estructura de datos diseñada para búsquedas en espacios métricos que cumplen la desigualdad triangular.

### Construcción
1. Si el subconjunto tiene **1 punto**, se crea una hoja. Si tiene **2**, se crea un nodo sin hijos.
2. Se seleccionan como pivotes $p_1$ y $p_2$ los dos puntos **más lejanos** del subconjunto.
3. Cada punto restante $x$ se asigna al pivote más cercano:
   * Si $d(x, p_1) \le d(x, p_2) \rightarrow$ **Subárbol Izquierdo**
   * En caso contrario $\rightarrow$ **Subárbol Derecho**
4. Se calculan los radios de cobertura $r_i = \max d(x, p_i)$ para cada rama y se repite recursivamente.

### Criterio de Poda (Consulta por Rango)
Dada una consulta $q$ y un radio $R \ge 0$, se evalúa un subárbol con pivote $p_i$ y radio de cobertura $r_i$:
* Si $d(q, p_i) \le R$, entonces $p_i$ es un resultado válido.
* **Regla de poda:** Si se cumple que:
  $$d(q, p_i) - r_i > R$$
  entonces **ningún punto** dentro de ese subárbol puede estar a distancia $\le R$ de $q$, por lo que la rama completa se **poda** de forma segura.