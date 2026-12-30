import tkinter as tk
from tkinter import ttk

INICIALES = [(2, 8), (3, 7), (1, 6), (4, 9), (3, 4), (2, 2),
             (5, 3), (7, 2), (8, 4), (9, 8), (7, 7), (6, 6)]

TEMAS = {
    "oscuro": dict(bg="#181b1f", inset="#13161a", fg="#ece9e2", muted="#727985",
                   grid="#22262c", axis="#495260", p1="#d98245", p2="#4ea8a0",
                   q="#c9b458", hit="#5fb878", pruned="#d66565", bis="#b8c0cc"),
    "claro": dict(bg="#fcfaf5", inset="#e8e2d5", fg="#1f2328", muted="#7a818c",
                  grid="#d8d0c0", axis="#9a9181", p1="#c25d22", p2="#247872",
                  q="#9e821c", hit="#2d8647", pruned="#b83b3b", bis="#434a54"),
}
METRICAS = {
    "Euclidiana (L2)": ("L2", "d(x,y) = √((x₁−y₁)² + (x₂−y₂)²)"),
    "Manhattan (L1)": ("L1", "d(x,y) = |x₁−y₁| + |x₂−y₂|"),
    "Chebyshev (L∞)": ("Linf", "d(x,y) = max(|x₁−y₁|, |x₂−y₂|)"),
}
GUIA = """ENTRADAS Y SALIDAS
• Construcción: conjunto S y una métrica d(x,y) que cumpla la desigualdad triangular.
• Consulta: objeto q y radio R ≥ 0.
• Salida: todos los objetos con d(q,x) ≤ R.

CONSTRUCCIÓN
1. Un subconjunto de 1 punto es una hoja; con 2, un nodo con ambos pivotes sin hijos.
2. Se eligen como pivotes p₁ y p₂ los dos puntos más lejanos.
3. Cada x va con el pivote más cercano: d(x,p₁) ≤ d(x,p₂) → Izq; si no → Der.
4. Se calculan r₁ y r₂ y se repite recursivamente.

CONSULTA POR RANGO
1. Calcular d(q,p₁) y d(q,p₂).
2. Si d(q,pᵢ) ≤ R, pᵢ es resultado.
3. Si d(q,pᵢ) − rᵢ > R, se poda el subárbol i.
4. Si no, se desciende.

VENTAJAS
• Sirve para cualquier dato con una métrica (texto, audio, grafos...).
• Fácil de entender e implementar.

DESVENTAJAS
• Las bolas de cobertura pueden solaparse.
• En dimensiones muy altas la poda pierde eficacia."""


def distancia(a, b, metrica):
    dx, dy = abs(a[0] - b[0]), abs(a[1] - b[1])
    if metrica == "L1":
        return dx + dy
    if metrica == "Linf":
        return max(dx, dy)
    return (dx * dx + dy * dy) ** 0.5


class Nodo:
    def __init__(self, num, lado, prof):
        self.id = f"N{num}"
        self.nombre = "Raíz" if prof == 0 else f"N{num} ({lado})"
        self.prof = prof
        self.p1 = self.p2 = None
        self.r1 = self.r2 = 0.0
        self.izq = self.der = None
        self.pts_izq, self.pts_der, self.tabla = [], [], []

    @property
    def hoja(self):
        return self.p2 is None


def construir(puntos, metrica):
    nodos, traza = {}, []

    def d(i, j):
        return distancia(puntos[i], puntos[j], metrica)

    def rec(sub, prof, lado):
        if not sub:
            return None
        n = Nodo(len(nodos) + 1, lado, prof)
        nodos[n.id] = n
        if len(sub) == 1:
            n.p1 = sub[0]
            traza.append((n.id, f"[Hoja {n.nombre}] Solo contiene a P{n.p1 + 1}."))
            return n
        pares = [(i, j) for k, i in enumerate(sub) for j in sub[k + 1:]]
        a, b = max(pares, key=lambda par: d(*par))
        n.p1, n.p2 = (a, b) if puntos[a][0] <= puntos[b][0] else (b, a)
        for i in sub:
            if i in (n.p1, n.p2):
                continue
            d1, d2 = d(i, n.p1), d(i, n.p2)
            if d1 <= d2:
                n.pts_izq.append(i)
                n.r1 = max(n.r1, d1)
            else:
                n.pts_der.append(i)
                n.r2 = max(n.r2, d2)
            n.tabla.append((i, d1, d2, "Izq" if d1 <= d2 else "Der"))
        traza.append((n.id, f"[{n.nombre}] p₁=P{n.p1 + 1}, p₂=P{n.p2 + 1}. "
                      f"Izq: {len(n.pts_izq)} (r₁={n.r1:.2f}), Der: {len(n.pts_der)} (r₂={n.r2:.2f})."))
        n.izq = rec(n.pts_izq, prof + 1, "Izq")
        n.der = rec(n.pts_der, prof + 1, "Der")
        return n

    return rec(list(range(len(puntos))), 0, "Raíz"), nodos, traza


def buscar(raiz, puntos, q, R, metrica):
    res = dict(evals=0, podas=0, hits=set(), filas=[], estados={}, traza=[])

    def podar(n):
        if n:
            res["estados"][n.id] = "pruned"
            podar(n.izq)
            podar(n.der)

    def visitar(n):
        res["estados"][n.id] = "visited"
        textos = []
        dist = []
        for p in (n.p1, n.p2):
            if p is None:
                continue
            v = distancia(q, puntos[p], metrica)
            dist.append(v)
            res["evals"] += 1
            if v <= R:
                res["hits"].add(p)
                res["estados"][n.id] = "hit"
            textos.append(f"d(q,P{p + 1})={v:.2f} {'≤ R ✓' if v <= R else '> R'}")
        res["traza"].append((n.id, f"[{n.nombre}] " + ", ".join(textos)))

        for i, (hijo, lado) in enumerate(((n.izq, "Izq"), (n.der, "Der"))):
            if not hijo:
                continue
            pivote, radio = ((n.p1, n.r1), (n.p2, n.r2))[i]
            cota = dist[i] - radio
            podado = cota > R
            res["filas"].append((f"P{pivote + 1} ({lado})", dist[i], radio, cota, podado))
            signo = ">" if podado else "≤"
            accion = "PODA" if podado else "EXPLORAR"
            res["traza"].append((hijo.id, f"  ↳ {accion} {lado}: {dist[i]:.2f} − {radio:.2f} "
                                          f"= {cota:.2f} {signo} {R:.2f}"))
            if podado:
                res["podas"] += 1
                podar(hijo)
            else:
                visitar(hijo)

    if raiz:
        visitar(raiz)
    return res


class App:
    PAD = 38

    def __init__(self, root):
        self.root = root
        root.title("Bisector Tree (BST) — Laboratorio Interactivo")
        root.geometry("1300x820")
        self.tema = "oscuro"
        self.puntos = list(INICIALES)
        self.q, self.sel, self.paso, self.timer = (5.0, 5.0), "N1", 0, None
        self.radio = tk.DoubleVar(value=2.8)
        self.metrica = tk.StringVar(value="Euclidiana (L2)")
        self.modo = tk.StringVar(value="consulta")
        self.vista = tk.StringVar(value="busqueda")
        self.ver = {k: tk.BooleanVar(value=True) for k in ("Radios", "Bisectriz", "Distancias")}
        self.crear_widgets()
        self.aplicar_tema()
        self.recalcular()

    def crear_widgets(self):
        barra = ttk.Frame(self.root, padding=6)
        barra.pack(fill="x")
        for texto, val in (("Mover consulta q", "consulta"), ("Añadir punto", "anadir")):
            ttk.Radiobutton(barra, text=texto, value=val, variable=self.modo).pack(side="left", padx=4)
        for nombre, var in self.ver.items():
            ttk.Checkbutton(barra, text=nombre, variable=var,
                            command=self.dibujar_plano).pack(side="left", padx=4)
        ttk.Button(barra, text="Resetear", command=self.resetear).pack(side="right")
        ttk.Button(barra, text="Claro / oscuro", command=self.cambiar_tema).pack(side="right", padx=4)

        cuerpo = ttk.PanedWindow(self.root, orient="horizontal")
        cuerpo.pack(fill="both", expand=True)
        izq, der = ttk.Frame(cuerpo, padding=6), ttk.Frame(cuerpo, padding=6)
        cuerpo.add(izq, weight=3)
        cuerpo.add(der, weight=2)

        self.plano = tk.Canvas(izq, highlightthickness=0, cursor="crosshair", height=440)
        self.plano.pack(fill="both", expand=True)
        self.plano.bind("<Configure>", lambda e: self.dibujar_plano())
        self.plano.bind("<Button-1>", self.clic)
        self.plano.bind("<B1-Motion>", self.arrastrar)
        self.arbol = tk.Canvas(izq, highlightthickness=0, height=280)
        self.arbol.pack(fill="x", pady=(6, 0))
        sx = ttk.Scrollbar(izq, orient="horizontal", command=self.arbol.xview)
        sx.pack(fill="x")
        self.arbol.configure(xscrollcommand=sx.set)

        fila = ttk.Frame(der)
        fila.pack(fill="x")
        combo = ttk.Combobox(fila, textvariable=self.metrica, values=list(METRICAS),
                             state="readonly", width=18)
        combo.pack(side="left")
        combo.bind("<<ComboboxSelected>>", lambda e: self.recalcular())
        ttk.Label(fila, text="  R:").pack(side="left")
        ttk.Scale(fila, from_=0.5, to=9, variable=self.radio,
                  command=self.cambiar_radio).pack(side="left", fill="x", expand=True)
        self.lbl_r = ttk.Label(fila, width=5)
        self.lbl_r.pack(side="left")
        self.info = ttk.Label(der, justify="left", wraplength=480)
        self.info.pack(fill="x", pady=6)

        tabs = ttk.Notebook(der)
        tabs.pack(fill="both", expand=True)
        t1, t2, t3 = (ttk.Frame(tabs, padding=4) for _ in range(3))
        for marco, nombre in ((t1, "Paso a paso"), (t2, "Tablas"), (t3, "Guía")):
            tabs.add(marco, text=nombre)

        modos = ttk.Frame(t1)
        modos.pack(fill="x")
        for texto, val in (("Búsqueda (q, R)", "busqueda"), ("Construcción", "construccion")):
            ttk.Radiobutton(modos, text=texto, value=val, variable=self.vista,
                            command=lambda: self.ir(0)).pack(side="left", padx=4)
        botones = ttk.Frame(t1)
        botones.pack(fill="x", pady=4)
        for texto, cmd in (("◀", lambda: self.ir(self.paso - 1)),
                           ("▶", lambda: self.ir(self.paso + 1)),
                           ("Reproducir / Pausa", self.reproducir),
                           ("Inicio", lambda: self.ir(0))):
            ttk.Button(botones, text=texto, command=cmd).pack(side="left", padx=2)
        self.lbl_paso = ttk.Label(botones)
        self.lbl_paso.pack(side="right")
        self.log = tk.Listbox(t1, font=("Courier", 10), activestyle="none")
        sl = ttk.Scrollbar(t1, orient="horizontal", command=self.log.xview)
        sl.pack(side="bottom", fill="x")
        self.log.pack(fill="both", expand=True)
        self.log.configure(xscrollcommand=sl.set)
        self.log.bind("<<ListboxSelect>>",
                      lambda e: self.log.curselection() and self.ir(self.log.curselection()[0]))

        ttk.Label(t2, text="Evaluación de poda").pack(anchor="w")
        self.t_poda = self.tabla(t2, ("Pivote", "d(q,p) − r", "vs. R", "Estado"))
        self.lbl_part = ttk.Label(t2)
        self.lbl_part.pack(anchor="w", pady=(8, 0))
        self.t_part = self.tabla(t2, ("Punto", "(x, y)", "d(x,p₁)", "d(x,p₂)", "Rama"))

        self.guia = tk.Text(t3, wrap="word", relief="flat", font=("Helvetica", 11))
        self.guia.insert("1.0", GUIA)
        self.guia.configure(state="disabled")
        self.guia.pack(fill="both", expand=True)

    def tabla(self, padre, columnas):
        t = ttk.Treeview(padre, columns=columnas, show="headings", height=8)
        for c in columnas:
            t.heading(c, text=c)
            t.column(c, width=90, anchor="center")
        t.pack(fill="both", expand=True)
        return t

    def aplicar_tema(self):
        c = self.c = TEMAS[self.tema]
        estilo = ttk.Style()
        estilo.theme_use("clam")
        estilo.configure(".", background=c["bg"], foreground=c["fg"], fieldbackground=c["inset"])
        estilo.configure("Treeview", background=c["inset"], fieldbackground=c["inset"])
        estilo.map("TCombobox", fieldbackground=[("readonly", c["inset"])])
        for clase in ("TButton", "TRadiobutton", "TCheckbutton", "TNotebook.Tab"):
            estilo.map(clase, background=[("active", c["grid"]), ("selected", c["inset"])])
        self.root.configure(bg=c["bg"])
        self.plano.configure(bg=c["inset"])
        self.arbol.configure(bg=c["inset"])
        for w in (self.log, self.guia):
            w.configure(bg=c["inset"], fg=c["fg"])

    def cambiar_tema(self):
        self.tema = "claro" if self.tema == "oscuro" else "oscuro"
        self.aplicar_tema()
        self.actualizar()

    def met(self):
        return METRICAS[self.metrica.get()][0]

    def recalcular(self):
        self.raiz, self.nodos, self.traza_c = construir(self.puntos, self.met())
        if self.sel not in self.nodos:
            self.sel = "N1"
        self.consultar()

    def consultar(self):
        self.res = buscar(self.raiz, self.puntos, self.q, self.radio.get(), self.met())
        self.paso = min(self.paso, len(self.traza()) - 1)
        self.actualizar()

    def traza(self):
        return self.res["traza"] if self.vista.get() == "busqueda" else self.traza_c

    def ir(self, i):
        self.paso = max(0, min(i, len(self.traza()) - 1))
        self.sel = self.traza()[self.paso][0]
        self.actualizar()

    def reproducir(self):
        if self.timer:
            self.root.after_cancel(self.timer)
            self.timer = None
            return

        def avanzar():
            if self.paso >= len(self.traza()) - 1:
                self.timer = None
                return
            self.ir(self.paso + 1)
            self.timer = self.root.after(1300, avanzar)

        self.timer = self.root.after(1300, avanzar)

    def resetear(self):
        self.puntos, self.q, self.sel, self.paso = list(INICIALES), (5.0, 5.0), "N1", 0
        self.radio.set(2.8)
        self.recalcular()

    def cambiar_radio(self, _=None):
        self.radio.set(round(self.radio.get(), 1))
        self.consultar()

    def a_px(self, x, y):
        w, h, p = self.plano.winfo_width(), self.plano.winfo_height(), self.PAD
        return p + x / 10 * (w - 2 * p), h - p - y / 10 * (h - 2 * p)

    def de_px(self, px, py):
        w, h, p = self.plano.winfo_width(), self.plano.winfo_height(), self.PAD
        x = (px - p) / (w - 2 * p) * 10
        y = (h - p - py) / (h - 2 * p) * 10
        return tuple(max(0.2, min(9.8, round(v, 1))) for v in (x, y))

    def clic(self, e):
        if self.modo.get() == "anadir":
            self.puntos.append(self.de_px(e.x, e.y))
            self.recalcular()
        else:
            self.arrastrar(e)

    def arrastrar(self, e):
        if self.modo.get() == "consulta":
            self.q = self.de_px(e.x, e.y)
            self.consultar()

    def bola(self, centro, r, color, dash=None):
        if r <= 0:
            return
        x, y = centro
        izq, arriba = self.a_px(x - r, y + r)
        der, abajo = self.a_px(x + r, y - r)
        cx, cy = self.a_px(x, y)
        estilo = dict(outline=color, width=2, fill="", dash=dash or ())
        if self.met() == "L2":
            self.plano.create_oval(izq, arriba, der, abajo, **estilo)
        elif self.met() == "L1":
            self.plano.create_polygon(cx, arriba, der, cy, cx, abajo, izq, cy, **estilo)
        else:
            self.plano.create_rectangle(izq, arriba, der, abajo, **estilo)

    def dibujar_plano(self):
        cv, c = self.plano, self.c
        if cv.winfo_width() < 100 or not hasattr(self, "res"):
            return
        cv.delete("all")
        for i in range(11):
            color = c["axis"] if i == 0 else c["grid"]
            cv.create_line(*self.a_px(i, 0), *self.a_px(i, 10), fill=color)
            cv.create_line(*self.a_px(0, i), *self.a_px(10, i), fill=color)
            x, y = self.a_px(i, 0)
            cv.create_text(x, y + 16, text=i, fill=c["muted"])
            x, y = self.a_px(0, i)
            cv.create_text(x - 16, y, text=i, fill=c["muted"])

        n = self.nodos.get(self.sel)
        if n and not n.hoja:
            a, b = self.puntos[n.p1], self.puntos[n.p2]
            if self.ver["Radios"].get():
                self.bola(a, n.r1, c["p1"], (6, 4))
                self.bola(b, n.r2, c["p2"], (6, 4))
            if self.ver["Bisectriz"].get() and a != b:
                mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
                ux, uy = a[1] - b[1], b[0] - a[0]
                t0, t1 = -1e9, 1e9
                for m, u in ((mx, ux), (my, uy)):
                    if u:
                        lo, hi = sorted(((0 - m) / u, (10 - m) / u))
                        t0, t1 = max(t0, lo), min(t1, hi)
                cv.create_line(*self.a_px(mx + ux * t0, my + uy * t0),
                               *self.a_px(mx + ux * t1, my + uy * t1),
                               fill=c["bis"], dash=(7, 5))
        self.bola(self.q, self.radio.get(), c["q"])

        qx, qy = self.a_px(*self.q)
        if n and self.ver["Distancias"].get():
            for p, color in ((n.p1, c["p1"]), (n.p2, c["p2"])):
                if p is None:
                    continue
                x, y = self.a_px(*self.puntos[p])
                cv.create_line(qx, qy, x, y, fill=color, dash=(4, 4))
                cv.create_text((qx + x) / 2, (qy + y) / 2, fill=color, font=("Courier", 10, "bold"),
                               text=f"{distancia(self.q, self.puntos[p], self.met()):.2f}")

        for i, punto in enumerate(self.puntos):
            x, y = self.a_px(*punto)
            color, r, nombre, borde = c["muted"], 6, f"P{i + 1}", c["bg"]
            if n:
                if i in n.pts_izq:
                    color = c["p1"]
                if i in n.pts_der:
                    color = c["p2"]
                if i == n.p1:
                    color, r, nombre, borde = c["p1"], 9, nombre + " (p₁)", c["fg"]
                if i == n.p2:
                    color, r, nombre, borde = c["p2"], 9, nombre + " (p₂)", c["fg"]
            if i in self.res["hits"]:
                borde = c["hit"]
                if r == 6:
                    color = c["hit"]
            cv.create_oval(x - r, y - r, x + r, y + r, fill=color, outline=borde, width=2)
            cv.create_text(x, y - 15, text=nombre, fill=c["fg"])
        cv.create_oval(qx - 7, qy - 7, qx + 7, qy + 7, fill=c["q"], outline="black", width=2)
        cv.create_text(qx, qy + 17, text="q", fill=c["q"], font=("Courier", 12, "bold"))

    def dibujar_arbol(self):
        cv, c = self.arbol, self.c
        cv.delete("all")
        orden = []

        def inorden(n):
            if n:
                inorden(n.izq)
                orden.append(n)
                inorden(n.der)

        inorden(self.raiz)
        pos = {n.id: (60 + k * 104, 30 + n.prof * 65) for k, n in enumerate(orden)}
        for n in orden:
            for hijo, color in ((n.izq, c["p1"]), (n.der, c["p2"])):
                if hijo:
                    (x1, y1), (x2, y2) = pos[n.id], pos[hijo.id]
                    cv.create_line(x1, y1 + 20, x2, y2 - 20, fill=color, width=2)
        for n in orden:
            x, y = pos[n.id]
            estado = self.res["estados"].get(n.id)
            borde = {"hit": c["hit"], "pruned": c["pruned"], "visited": c["q"]}.get(estado, c["muted"])
            if n.id == self.sel:
                borde = c["p1"]
            cv.create_rectangle(x - 46, y - 20, x + 46, y + 20, fill=c["bg"], outline=borde,
                                width=4 if n.id == self.sel else 2, tags=n.id)
            titulo = f"P{n.p1 + 1}" if n.hoja else f"P{n.p1 + 1} | P{n.p2 + 1}"
            sub = "Hoja" if n.hoja else f"r₁:{n.r1:.2f} r₂:{n.r2:.2f}"
            cv.create_text(x, y - 7, text=titulo, fill=c["fg"], font=("Courier", 10, "bold"), tags=n.id)
            cv.create_text(x, y + 9, text=sub, fill=c["fg"], font=("Courier", 8), tags=n.id)
            cv.tag_bind(n.id, "<Button-1>", lambda e, i=n.id: self.seleccionar(i))
        cv.configure(scrollregion=cv.bbox("all"))

    def seleccionar(self, nodo_id):
        self.sel = nodo_id
        self.actualizar()

    def actualizar(self):
        R, total, ev = self.radio.get(), len(self.puntos), self.res["evals"]
        n = self.nodos[self.sel]
        self.lbl_r.configure(text=f"{R:.1f}")
        hits = ", ".join(f"P{i + 1}" for i in sorted(self.res["hits"])) or "ninguno"
        self.info.configure(text=(
            f"q = ({self.q[0]:.2f}, {self.q[1]:.2f})    {METRICAS[self.metrica.get()][1]}\n"
            f"Distancias BST: {ev}   Fuerza bruta: {total}   "
            f"Ahorro: {max(0, round((total - ev) / total * 100))}%   Podas: {self.res['podas']}\n"
            f"Resultados: {hits}\n"
            "Poda: d(q,pᵢ) − rᵢ > R     Radio: rᵢ = max d(x,pᵢ)"))

        self.log.delete(0, "end")
        for i, (_, texto) in enumerate(self.traza()):
            self.log.insert("end", f"{i + 1}. {texto}")
        self.log.itemconfigure(self.paso, foreground=self.c["q"], background=self.c["grid"])
        self.log.see(self.paso)
        self.lbl_paso.configure(text=f"Paso {self.paso + 1} / {len(self.traza())}")

        self.t_poda.delete(*self.t_poda.get_children())
        for nombre, d, r, cota, podado in self.res["filas"]:
            self.t_poda.insert("", "end", values=(
                nombre, f"{d:.2f} − {r:.2f} = {cota:.2f}", f"{'>' if podado else '≤'} {R:.2f}",
                "PODADO" if podado else "EXPLORAR"))
        self.lbl_part.configure(text=f"Tabla de partición — {n.nombre}")
        self.t_part.delete(*self.t_part.get_children())
        for i, d1, d2, rama in n.tabla:
            x, y = self.puntos[i]
            self.t_part.insert("", "end", values=(
                f"P{i + 1}", f"({x:.1f}, {y:.1f})", f"{d1:.2f}", f"{d2:.2f}", rama))

        self.dibujar_arbol()
        self.dibujar_plano()


if __name__ == "__main__":
    ventana = tk.Tk()
    App(ventana)
    ventana.mainloop()