"""Ventana principal de la aplicación de gestión de clientes.

Interfaz gráfica construida con Tkinter y ttk que permite realizar
operaciones CRUD sobre clientes, delegando la lógica de negocio en
ClienteController.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from models import Cliente
from controllers import ClienteController


class MainWindow:
    """Ventana principal con formulario, tabla de clientes y barra de herramientas.

    Attributes:
        root: Ventana raíz de Tkinter.
        controller: Instancia de ClienteController para operaciones CRUD.
        tree: ttk.Treeview que muestra la lista de clientes.
        entries: Diccionario con los widgets de entrada del formulario.
    """

    def __init__(self, root: tk.Tk, controller: ClienteController) -> None:
        self.root = root
        self.controller = controller
        self.root.title("Sistema de Gestión de Clientes")
        self.root.geometry("1000x600")

        self._crear_menu()
        self._crear_barra_herramientas()
        self._crear_formulario()
        self._crear_tabla()
        self._crear_barra_busqueda()

        self.refrescar_tabla()

    # ------------------------------------------------------------------ #
    # Construcción de la interfaz
    # ------------------------------------------------------------------ #
    def _crear_menu(self) -> None:
        """Crea la barra de menú superior."""
        menu_bar = tk.Menu(self.root)

        menu_archivo = tk.Menu(menu_bar, tearoff=0)
        menu_archivo.add_command(label="Salir", command=self.root.quit)
        menu_bar.add_cascade(label="Archivo", menu=menu_archivo)

        menu_clientes = tk.Menu(menu_bar, tearoff=0)
        menu_clientes.add_command(label="Agregar", command=self.agregar_cliente)
        menu_clientes.add_command(label="Refrescar", command=self.refrescar_tabla)
        menu_bar.add_cascade(label="Clientes", menu=menu_clientes)

        menu_ayuda = tk.Menu(menu_bar, tearoff=0)
        menu_ayuda.add_command(label="Acerca de", command=self._mostrar_acerca_de)
        menu_bar.add_cascade(label="Ayuda", menu=menu_ayuda)

        self.root.config(menu=menu_bar)

    def _crear_barra_herramientas(self) -> None:
        """Crea la barra de herramientas con botones de acción."""
        frame = ttk.Frame(self.root)
        frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Button(frame, text="Agregar", command=self.agregar_cliente).pack(side=tk.LEFT, padx=2)
        ttk.Button(frame, text="Modificar", command=self.modificar_cliente).pack(side=tk.LEFT, padx=2)
        ttk.Button(frame, text="Eliminar", command=self.eliminar_cliente).pack(side=tk.LEFT, padx=2)
        ttk.Button(frame, text="Limpiar", command=self.limpiar_formulario).pack(side=tk.LEFT, padx=2)
        ttk.Button(frame, text="Refrescar", command=self.refrescar_tabla).pack(side=tk.LEFT, padx=2)

    def _crear_formulario(self) -> None:
        """Crea el formulario de entrada de datos del cliente."""
        frame = ttk.LabelFrame(self.root, text="Datos del Cliente")
        frame.pack(fill=tk.X, padx=5, pady=5)

        self.entries: dict[str, ttk.Entry] = {}

        campos = [
            ("Nombre:", "nombre"),
            ("Email:", "email"),
            ("Teléfono:", "telefono"),
            ("Dirección:", "direccion"),
            ("Ciudad:", "ciudad"),
        ]

        for i, (etiqueta, clave) in enumerate(campos):
            ttk.Label(frame, text=etiqueta).grid(row=i // 3, column=(i % 3) * 2, padx=5, pady=3, sticky=tk.E)
            entry = ttk.Entry(frame, width=30)
            entry.grid(row=i // 3, column=(i % 3) * 2 + 1, padx=5, pady=3, sticky=tk.W)
            self.entries[clave] = entry

    def _crear_tabla(self) -> None:
        """Crea la tabla (Treeview) que lista los clientes."""
        frame = ttk.Frame(self.root)
        frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        columnas = ("id_cliente", "nombre", "email", "telefono", "direccion", "ciudad")
        self.tree = ttk.Treeview(frame, columns=columnas, show="headings", selectmode="browse")

        encabezados = {
            "id_cliente": "ID",
            "nombre": "Nombre",
            "email": "Email",
            "telefono": "Teléfono",
            "direccion": "Dirección",
            "ciudad": "Ciudad",
        }
        anchos = {"id_cliente": 50, "nombre": 150, "email": 200, "telefono": 100, "direccion": 200, "ciudad": 120}

        for col in columnas:
            self.tree.heading(col, text=encabezados[col])
            self.tree.column(col, width=anchos[col], anchor=tk.W)

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree.bind("<Double-1>", self._cargar_cliente_desde_tabla)

    def _crear_barra_busqueda(self) -> None:
        """Crea el campo de búsqueda con filtrado en tiempo real."""
        frame = ttk.Frame(self.root)
        frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(frame, text="Buscar:").pack(side=tk.LEFT, padx=5)
        self.entry_busqueda = ttk.Entry(frame, width=40)
        self.entry_busqueda.pack(side=tk.LEFT, padx=5)
        self.entry_busqueda.bind("<KeyRelease>", lambda _e: self.buscar_clientes())
        ttk.Button(frame, text="Limpiar búsqueda", command=self.limpiar_busqueda).pack(side=tk.LEFT, padx=5)

    # ------------------------------------------------------------------ #
    # Acciones CRUD
    # ------------------------------------------------------------------ #
    def obtener_datos_formulario(self) -> Cliente:
        """Construye un objeto Cliente a partir de los campos del formulario."""
        return Cliente(
            nombre=self.entries["nombre"].get().strip(),
            email=self.entries["email"].get().strip(),
            telefono=self.entries["telefono"].get().strip(),
            direccion=self.entries["direccion"].get().strip(),
            ciudad=self.entries["ciudad"].get().strip(),
        )

    def agregar_cliente(self) -> None:
        """Valida y registra un nuevo cliente, luego refresca la tabla."""
        try:
            cliente = self.obtener_datos_formulario()
            self.controller.crear_cliente(cliente)
            self.limpiar_formulario()
            self.refrescar_tabla()
            messagebox.showinfo("Éxito", "Cliente agregado correctamente.")
        except ValueError as error:
            messagebox.showwarning("Validación", str(error))

    def modificar_cliente(self) -> None:
        """Actualiza el cliente seleccionado en la tabla."""
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Selección", "Seleccione un cliente de la tabla.")
            return

        valores = self.tree.item(seleccion[0], "values")
        id_cliente = int(valores[0])

        try:
            cliente = self.obtener_datos_formulario()
            cliente.id_cliente = id_cliente
            self.controller.actualizar_cliente(cliente)
            self.limpiar_formulario()
            self.refrescar_tabla()
            messagebox.showinfo("Éxito", "Cliente actualizado correctamente.")
        except ValueError as error:
            messagebox.showwarning("Validación", str(error))

    def eliminar_cliente(self) -> None:
        """Elimina el cliente seleccionado tras confirmación del usuario."""
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Selección", "Seleccione un cliente de la tabla.")
            return

        valores = self.tree.item(seleccion[0], "values")
        id_cliente = int(valores[0])
        nombre = valores[1]

        if not messagebox.askyesno("Confirmar", f"¿Eliminar al cliente '{nombre}'?"):
            return

        self.controller.eliminar_cliente(id_cliente)
        self.refrescar_tabla()

    def limpiar_formulario(self) -> None:
        """Vacía todos los campos del formulario y deselects la tabla."""
        for entry in self.entries.values():
            entry.delete(0, tk.END)
        self.tree.selection_remove(self.tree.selection())

    def refrescar_tabla(self) -> None:
        """Recarga todos los clientes en la tabla desde la base de datos."""
        for fila in self.tree.get_children():
            self.tree.delete(fila)

        clientes = self.controller.obtener_todos_los_clientes()
        for cliente in clientes:
            self.tree.insert(
                "", tk.END,
                values=(
                    cliente.id_cliente,
                    cliente.nombre,
                    cliente.email,
                    cliente.telefono,
                    cliente.direccion,
                    cliente.ciudad,
                ),
            )

    def buscar_clientes(self) -> None:
        """Filtra la tabla según el texto escrito en el campo de búsqueda."""
        termino = self.entry_busqueda.get().strip()
        for fila in self.tree.get_children():
            self.tree.delete(fila)

        clientes = self.controller.buscar_clientes(termino)
        for cliente in clientes:
            self.tree.insert(
                "", tk.END,
                values=(
                    cliente.id_cliente,
                    cliente.nombre,
                    cliente.email,
                    cliente.telefono,
                    cliente.direccion,
                    cliente.ciudad,
                ),
            )
    # ------------------------------------------------------------------ #
    # Eventos de la tabla
    # ------------------------------------------------------------------ #
    def _cargar_cliente_desde_tabla(self, event: tk.Event) -> None:
        """Carga los datos del cliente seleccionado (doble clic) al formulario."""
        seleccion = self.tree.selection()
        if not seleccion:
            return

        valores = self.tree.item(seleccion[0], "values")
        self.limpiar_formulario()

        self.entries["nombre"].insert(0, valores[1])
        self.entries["email"].insert(0, valores[2])
        self.entries["telefono"].insert(0, valores[3])
        self.entries["direccion"].insert(0, valores[4])
        self.entries["ciudad"].insert(0, valores[5])

    # ------------------------------------------------------------------ #
    # Utilidades
    # ------------------------------------------------------------------ #
    def _mostrar_acerca_de(self) -> None:
        """Muestra un cuadro de diálogo con información de la aplicación."""
        messagebox.showinfo(
            "Acerca de",
            "Sistema de Gestión de Clientes\n"
            "Interfaz gráfica con Tkinter/ttk y base de datos SQLite.\n"
            "Arquitectura en capas: Modelo - Controlador - Vista.",
        )

    def limpiar_busqueda(self) -> None:
        """Limpia el campo de búsqueda y restaura la tabla completa."""
        self.entry_busqueda.delete(0, tk.END)
        self.refrescar_tabla()
