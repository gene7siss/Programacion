import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Optional

DB_NAME = "presupuesto.db"

# Paleta celeste limpia y moderna
BG_PRINCIPAL = "#E0F2FE"
BG_TARJETA = "#F0F9FF"
BG_ENCABEZADO = "#BAE6FD"
COLOR_ACENTO = "#0284C7"
COLOR_ACENTO_HOVER = "#0369A1"
COLOR_PELIGRO = "#DC2626"
COLOR_TEXTO = "#0F172A"


def conectar_db(db_name: str = DB_NAME) -> sqlite3.Connection:
    conn = sqlite3.connect(db_name)
    conn.row_factory = sqlite3.Row
    return conn


def inicializar_db(conn: sqlite3.Connection) -> None:
    with conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS articulos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                categoria TEXT NOT NULL,
                cantidad INTEGER NOT NULL CHECK (cantidad > 0),
                precio_unitario REAL NOT NULL CHECK (precio_unitario >= 0),
                descripcion TEXT NOT NULL
            )
            """
        )


class GestorPresupuestoApp:
    def __init__(self, root: tk.Tk, conn: sqlite3.Connection) -> None:
        self.root = root
        self.conn = conn
        self.articulo_editando_id: Optional[int] = None

        self.root.title("Gestor de Presupuesto - Artículos")
        self.root.geometry("1120x680")
        self.root.minsize(980, 620)
        self.root.configure(bg=BG_PRINCIPAL)

        self._configurar_estilos()
        self._construir_interfaz()
        self._centrar_ventana()
        self.cargar_articulos()

        self.root.lift()
        self.root.attributes("-topmost", True)
        self.root.after(200, lambda: self.root.attributes("-topmost", False))

    def _centrar_ventana(self) -> None:
        self.root.update_idletasks()
        ancho = self.root.winfo_width()
        alto = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.root.winfo_screenheight() // 2) - (alto // 2)
        self.root.geometry(f"{ancho}x{alto}+{max(x, 0)}+{max(y, 0)}")

    def _configurar_estilos(self) -> None:
        estilo = ttk.Style(self.root)
        estilo.theme_use("clam")

        estilo.configure(
            "Celeste.Treeview",
            background="#FFFFFF",
            foreground=COLOR_TEXTO,
            fieldbackground="#FFFFFF",
            rowheight=28,
            font=("Segoe UI", 10),
        )
        estilo.configure(
            "Celeste.Treeview.Heading",
            background=BG_ENCABEZADO,
            foreground=COLOR_TEXTO,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
        )
        estilo.map(
            "Celeste.Treeview",
            background=[("selected", "#7DD3FC")],
            foreground=[("selected", COLOR_TEXTO)],
        )

    def _construir_interfaz(self) -> None:
        # Encabezado superior
        header = tk.Frame(self.root, bg=BG_ENCABEZADO, padx=22, pady=14)
        header.pack(fill="x")

        tk.Label(
            header,
            text="Sistema de Registro de Presupuesto",
            bg=BG_ENCABEZADO,
            fg=COLOR_TEXTO,
            font=("Segoe UI", 16, "bold"),
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Registra, busca, edita y elimina artículos de tu presupuesto",
            bg=BG_ENCABEZADO,
            fg="#334155",
            font=("Segoe UI", 10),
        ).pack(anchor="w")

        # Contenedor principal
        main_frame = tk.Frame(self.root, bg=BG_PRINCIPAL, padx=18, pady=16)
        main_frame.pack(fill="both", expand=True)

        # Panel izquierdo: Formulario ordenado con pack() para evitar solapamientos
        form_card = tk.LabelFrame(
            main_frame,
            text=" Datos del artículo ",
            bg=BG_TARJETA,
            fg=COLOR_TEXTO,
            font=("Segoe UI", 11, "bold"),
            padx=16,
            pady=14,
            relief="groove",
            bd=2,
            width=310,
        )
        form_card.pack(side="left", fill="y", padx=(0, 16))
        form_card.pack_propagate(False)

        self.var_nombre = tk.StringVar()
        self.var_categoria = tk.StringVar()
        self.var_cantidad = tk.StringVar()
        self.var_precio = tk.StringVar()
        self.var_descripcion = tk.StringVar()

        self._crear_campo(form_card, "Nombre:", self.var_nombre)
        self._crear_campo(form_card, "Categoría:", self.var_categoria)
        self._crear_campo(form_card, "Cantidad:", self.var_cantidad)
        self._crear_campo(form_card, "Precio unitario ($):", self.var_precio)
        self._crear_campo(form_card, "Descripción:", self.var_descripcion)

        self.btn_guardar = tk.Button(
            form_card,
            text="Registrar artículo",
            bg=COLOR_ACENTO,
            fg="#FFFFFF",
            activebackground=COLOR_ACENTO_HOVER,
            activeforeground="#FFFFFF",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=12,
            pady=9,
            cursor="hand2",
            command=self.guardar_articulo,
        )
        self.btn_guardar.pack(fill="x", pady=(18, 8))

        tk.Button(
            form_card,
            text="Limpiar campos",
            bg="#E0F2FE",
            fg=COLOR_TEXTO,
            activebackground="#BAE6FD",
            font=("Segoe UI", 10),
            relief="flat",
            padx=12,
            pady=7,
            cursor="hand2",
            command=self.limpiar_formulario,
        ).pack(fill="x")

        # Panel derecho: Búsqueda, tabla y acciones
        right_panel = tk.Frame(main_frame, bg=BG_PRINCIPAL)
        right_panel.pack(side="right", fill="both", expand=True)

        # Barra de búsqueda
        search_card = tk.Frame(right_panel, bg=BG_TARJETA, padx=12, pady=10, relief="groove", bd=2)
        search_card.pack(fill="x", pady=(0, 12))

        tk.Label(
            search_card,
            text="Buscar por:",
            bg=BG_TARJETA,
            fg=COLOR_TEXTO,
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left", padx=(0, 6))

        self.criterio_busqueda = ttk.Combobox(
            search_card,
            values=["Nombre", "Categoría"],
            state="readonly",
            width=12,
            font=("Segoe UI", 10),
        )
        self.criterio_busqueda.set("Nombre")
        self.criterio_busqueda.pack(side="left", padx=(0, 8))

        self.var_busqueda = tk.StringVar()
        entrada_busqueda = tk.Entry(
            search_card,
            textvariable=self.var_busqueda,
            font=("Segoe UI", 10),
            bg="#FFFFFF",
            fg=COLOR_TEXTO,
            relief="solid",
            bd=1,
        )
        entrada_busqueda.pack(side="left", fill="x", expand=True, padx=(0, 8), ipady=3)
        entrada_busqueda.bind("<Return>", lambda _event: self.buscar_articulos())

        tk.Button(
            search_card,
            text="Buscar",
            bg=COLOR_ACENTO,
            fg="#FFFFFF",
            activebackground=COLOR_ACENTO_HOVER,
            activeforeground="#FFFFFF",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=14,
            pady=4,
            cursor="hand2",
            command=self.buscar_articulos,
        ).pack(side="left", padx=(0, 6))

        tk.Button(
            search_card,
            text="Ver todos",
            bg="#BAE6FD",
            fg=COLOR_TEXTO,
            activebackground="#7DD3FC",
            font=("Segoe UI", 10),
            relief="flat",
            padx=12,
            pady=4,
            cursor="hand2",
            command=self.cargar_articulos,
        ).pack(side="left")

        # Tabla de artículos
        table_frame = tk.Frame(right_panel, bg=BG_TARJETA, padx=8, pady=8, relief="groove", bd=2)
        table_frame.pack(fill="both", expand=True)

        columnas = ("id", "nombre", "categoria", "cantidad", "precio", "subtotal", "descripcion")
        self.tabla = ttk.Treeview(
            table_frame,
            columns=columnas,
            show="headings",
            style="Celeste.Treeview",
        )

        config_columnas = [
            ("id", "ID", 48, "center"),
            ("nombre", "Nombre", 155, "w"),
            ("categoria", "Categoría", 120, "w"),
            ("cantidad", "Cant.", 65, "center"),
            ("precio", "P. Unit.", 90, "e"),
            ("subtotal", "Subtotal", 95, "e"),
            ("descripcion", "Descripción", 200, "w"),
        ]

        for col_id, texto, ancho, ancla in config_columnas:
            self.tabla.heading(col_id, text=texto)
            self.tabla.column(col_id, width=ancho, anchor=ancla)

        scroll_y = ttk.Scrollbar(table_frame, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scroll_y.set)

        self.tabla.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")

        # Barra inferior: Total y botones de editar / eliminar
        bottom_bar = tk.Frame(right_panel, bg=BG_TARJETA, padx=12, pady=10, relief="groove", bd=2)
        bottom_bar.pack(fill="x", pady=(12, 0))

        self.lbl_total = tk.Label(
            bottom_bar,
            text="Total del presupuesto: $0.00 (0 artículos)",
            bg=BG_TARJETA,
            fg=COLOR_TEXTO,
            font=("Segoe UI", 11, "bold"),
        )
        self.lbl_total.pack(side="left")

        tk.Button(
            bottom_bar,
            text="Eliminar",
            bg=COLOR_PELIGRO,
            fg="#FFFFFF",
            activebackground="#B91C1C",
            activeforeground="#FFFFFF",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=14,
            pady=5,
            cursor="hand2",
            command=self.eliminar_articulo,
        ).pack(side="right")

        tk.Button(
            bottom_bar,
            text="Editar seleccionado",
            bg="#0284C7",
            fg="#FFFFFF",
            activebackground="#0369A1",
            activeforeground="#FFFFFF",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=14,
            pady=5,
            cursor="hand2",
            command=self.cargar_para_editar,
        ).pack(side="right", padx=(0, 8))

    def _crear_campo(self, parent: tk.Widget, etiqueta: str, variable: tk.StringVar) -> None:
        tk.Label(
            parent,
            text=etiqueta,
            bg=BG_TARJETA,
            fg=COLOR_TEXTO,
            font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w", pady=(6, 2))

        tk.Entry(
            parent,
            textvariable=variable,
            font=("Segoe UI", 10),
            bg="#FFFFFF",
            fg=COLOR_TEXTO,
            relief="solid",
            bd=1,
        ).pack(fill="x", ipady=4, pady=(0, 4))

    def _validar_formulario(self) -> Optional[tuple[str, str, int, float, str]]:
        nombre = self.var_nombre.get().strip()
        categoria = self.var_categoria.get().strip()
        cantidad_str = self.var_cantidad.get().strip()
        precio_str = self.var_precio.get().strip().replace(",", ".")
        descripcion = self.var_descripcion.get().strip()

        if not nombre or not categoria or not descripcion:
            messagebox.showwarning(
                "Campos incompletos",
                "Nombre, categoría y descripción son obligatorios.",
            )
            return None

        try:
            cantidad = int(cantidad_str)
            if cantidad <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning(
                "Cantidad inválida",
                "La cantidad debe ser un número entero mayor que 0.",
            )
            return None

        try:
            precio = float(precio_str)
            if precio < 0:
                raise ValueError
            precio = round(precio, 2)
        except ValueError:
            messagebox.showwarning(
                "Precio inválido",
                "El precio unitario debe ser un número mayor o igual a 0 (ej. 15.50).",
            )
            return None

        return nombre, categoria, cantidad, precio, descripcion

    def guardar_articulo(self) -> None:
        datos = self._validar_formulario()
        if not datos:
            return

        nombre, categoria, cantidad, precio, descripcion = datos

        try:
            with self.conn:
                if self.articulo_editando_id is None:
                    self.conn.execute(
                        """
                        INSERT INTO articulos (nombre, categoria, cantidad, precio_unitario, descripcion)
                        VALUES (?, ?, ?, ?, ?)
                        """,
                        (nombre, categoria, cantidad, precio, descripcion),
                    )
                    messagebox.showinfo("Éxito", "Artículo registrado correctamente.")
                else:
                    self.conn.execute(
                        """
                        UPDATE articulos
                        SET nombre = ?, categoria = ?, cantidad = ?, precio_unitario = ?, descripcion = ?
                        WHERE id = ?
                        """,
                        (
                            nombre,
                            categoria,
                            cantidad,
                            precio,
                            descripcion,
                            self.articulo_editando_id,
                        ),
                    )
                    messagebox.showinfo("Éxito", "Artículo actualizado correctamente.")

            self.limpiar_formulario()
            self.cargar_articulos()
        except sqlite3.Error as exc:
            messagebox.showerror("Error de base de datos", f"No se pudo guardar:\n{exc}")

    def limpiar_formulario(self) -> None:
        self.articulo_editando_id = None
        self.var_nombre.set("")
        self.var_categoria.set("")
        self.var_cantidad.set("")
        self.var_precio.set("")
        self.var_descripcion.set("")
        self.btn_guardar.config(text="Registrar artículo")

    def _renderizar_filas(self, filas: list[sqlite3.Row]) -> None:
        for item in self.tabla.get_children():
            self.tabla.delete(item)

        total = 0.0
        for fila in filas:
            subtotal = fila["cantidad"] * fila["precio_unitario"]
            total += subtotal
            self.tabla.insert(
                "",
                "end",
                iid=str(fila["id"]),
                values=(
                    fila["id"],
                    fila["nombre"],
                    fila["categoria"],
                    fila["cantidad"],
                    f"${fila['precio_unitario']:,.2f}",
                    f"${subtotal:,.2f}",
                    fila["descripcion"],
                ),
            )

        self.lbl_total.config(
            text=f"Total del presupuesto: ${total:,.2f} ({len(filas)} artículo(s))"
        )

    def cargar_articulos(self) -> None:
        self.var_busqueda.set("")
        try:
            cursor = self.conn.execute(
                """
                SELECT id, nombre, categoria, cantidad, precio_unitario, descripcion
                FROM articulos
                ORDER BY id ASC
                """
            )
            self._renderizar_filas(cursor.fetchall())
        except sqlite3.Error as exc:
            messagebox.showerror("Error", f"No se pudieron cargar los artículos:\n{exc}")

    def buscar_articulos(self) -> None:
        termino = self.var_busqueda.get().strip()
        if not termino:
            self.cargar_articulos()
            return

        campo = "nombre" if self.criterio_busqueda.get() == "Nombre" else "categoria"
        patron = f"%{termino}%"

        try:
            cursor = self.conn.execute(
                f"""
                SELECT id, nombre, categoria, cantidad, precio_unitario, descripcion
                FROM articulos
                WHERE LOWER({campo}) LIKE LOWER(?)
                ORDER BY id ASC
                """,
                (patron,),
            )
            filas = cursor.fetchall()
            self._renderizar_filas(filas)
            if not filas:
                messagebox.showinfo(
                    "Sin resultados",
                    f"No se encontraron artículos con {campo} que coincida con '{termino}'.",
                )
        except sqlite3.Error as exc:
            messagebox.showerror("Error", f"Error al buscar:\n{exc}")

    def cargar_para_editar(self) -> None:
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning(
                "Selecciona un artículo",
                "Haz clic en un artículo de la tabla antes de pulsar 'Editar seleccionado'.",
            )
            return

        articulo_id = int(seleccion[0])
        cursor = self.conn.execute(
            """
            SELECT id, nombre, categoria, cantidad, precio_unitario, descripcion
            FROM articulos
            WHERE id = ?
            """,
            (articulo_id,),
        )
        fila = cursor.fetchone()
        if not fila:
            messagebox.showerror("Error", "El artículo ya no existe en la base de datos.")
            self.cargar_articulos()
            return

        self.articulo_editando_id = fila["id"]
        self.var_nombre.set(fila["nombre"])
        self.var_categoria.set(fila["categoria"])
        self.var_cantidad.set(str(fila["cantidad"]))
        self.var_precio.set(f"{fila['precio_unitario']:.2f}")
        self.var_descripcion.set(fila["descripcion"])
        self.btn_guardar.config(text="Guardar cambios")

    def eliminar_articulo(self) -> None:
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning(
                "Selecciona un artículo",
                "Haz clic en un artículo de la tabla antes de pulsar 'Eliminar'.",
            )
            return

        articulo_id = int(seleccion[0])
        valores = self.tabla.item(seleccion[0], "values")
        nombre_articulo = valores[1] if len(valores) > 1 else f"ID {articulo_id}"

        confirmar = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Seguro que deseas eliminar '{nombre_articulo}' (ID {articulo_id})?",
        )
        if not confirmar:
            return

        try:
            with self.conn:
                self.conn.execute("DELETE FROM articulos WHERE id = ?", (articulo_id,))
            if self.articulo_editando_id == articulo_id:
                self.limpiar_formulario()
            self.cargar_articulos()
            messagebox.showinfo("Eliminado", "Artículo eliminado correctamente.")
        except sqlite3.Error as exc:
            messagebox.showerror("Error", f"No se pudo eliminar el artículo:\n{exc}")


def main() -> None:
    conn = conectar_db()
    inicializar_db(conn)

    root = tk.Tk()
    GestorPresupuestoApp(root, conn)

    def al_cerrar() -> None:
        conn.close()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", al_cerrar)
    root.mainloop()


if __name__ == "__main__":
    main()