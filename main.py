import tkinter as tk
from tkinter import ttk, messagebox

from database import conectar_bd
from alumnos_insert import VentanaInsertar
from alumnos_buscar import VentanaBuscar
from alumnos_listar import VentanaListar
from alumnos_actualizar import VentanaActualizar
from alumnos_editar import VentanaEditar
from alumnos_eliminar import VentanaEliminar
from reportes_generar import VentanaReportes

class App:
    def __init__(self):
        try:
            self.connection = conectar_bd()
        except Exception as e:
            messagebox.showerror("Error de conexión", f"No se pudo conectar a la base de datos: {str(e)}")
            return

        self.root = tk.Tk()
        self.root.title("Sistema de Gestión Escolar")
        self.root.geometry("700x700")
        self.root.configure(bg='#f0f8ff')
        self.root.resizable(True, True)

        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.configure_styles()
        self.center_window()
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        self.crear_menu()
        self.root.mainloop()

    # --- estilos, centrar ventana y menú se mantienen igual ---
    def configure_styles(self):
        self.style.configure('Titulo.TLabel', font=('Arial', 18, 'bold'), foreground='#2c3e50', background='#f0f8ff')
        self.style.configure('Boton.TButton', font=('Arial', 11), padding=8, foreground='white', background='#3498db')
        self.style.map('Boton.TButton', background=[('active', '#2980b9')])
        self.style.configure('BotonEditar.TButton', font=('Arial', 11), padding=8, foreground='white', background='#ffc107')
        self.style.map('BotonEditar.TButton', background=[('active', '#e0a800')])
        self.style.configure('BotonEliminar.TButton', font=('Arial', 11), padding=8, foreground='white', background='#dc3545')
        self.style.map('BotonEliminar.TButton', background=[('active', '#c82333')])
        self.style.configure('BotonReportes.TButton', font=('Arial', 11), padding=8, foreground='white', background='#17a2b8')
        self.style.map('BotonReportes.TButton', background=[('active', '#138496')])
        self.style.configure('Salir.TButton', font=('Arial', 11), padding=8, foreground='white', background='#6c757d')
        self.style.map('Salir.TButton', background=[('active', '#5a6268')])

    def center_window(self):
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')

    def crear_menu(self):
        main_frame = ttk.Frame(self.root, padding="20", style='Main.TFrame')
        main_frame.pack(fill=tk.BOTH, expand=True)

        title_label = ttk.Label(main_frame, text="📚 SISTEMA DE GESTIÓN ESCOLAR", style='Titulo.TLabel')
        title_label.pack(pady=20)

        button_frame = ttk.Frame(main_frame, style='Main.TFrame')
        button_frame.pack(pady=20, fill=tk.BOTH, expand=True)

        gestion_label = ttk.Label(button_frame, text="GESTIÓN DE ALUMNOS", font=('Arial', 12, 'bold'), foreground='#2c3e50')
        gestion_label.grid(row=0, column=0, columnspan=2, pady=(0, 10), sticky=tk.W)

        buttons_gestion = [
            ("➕ Insertar nuevo alumno", lambda: VentanaInsertar(self.connection), 'Boton.TButton', 1, 0),
            ("🔍 Buscar alumno", lambda: VentanaBuscar(self.connection), 'Boton.TButton', 1, 1),
            ("👥 Listar todos los alumnos", lambda: VentanaListar(self.connection), 'Boton.TButton', 2, 0),
            ("✏️ Editar alumno", self.abrir_editar_alumno, 'BotonEditar.TButton', 2, 1),
            ("🗑️ Eliminar alumno", lambda: VentanaEliminar(self.connection), 'BotonEliminar.TButton', 3, 0),
            ("📊 Generar Reportes", lambda: VentanaReportes(self.connection), 'BotonReportes.TButton', 3, 1)
        ]

        for text, command, style, row, col in buttons_gestion:
            btn = ttk.Button(button_frame, text=text, command=command, style=style, width=25)
            btn.grid(row=row, column=col, padx=10, pady=8, sticky=tk.EW)

        otras_label = ttk.Label(button_frame, text="OTRAS OPERACIONES", font=('Arial', 12, 'bold'), foreground='#2c3e50')
        otras_label.grid(row=4, column=0, columnspan=2, pady=(20, 10), sticky=tk.W)

        buttons_otras = [
            ("🔄 Actualizar ciclo escolar", lambda: VentanaActualizar(self.connection), 'Boton.TButton', 5, 0)
        ]

        for text, command, style, row, col in buttons_otras:
            btn = ttk.Button(button_frame, text=text, command=command, style=style, width=25)
            btn.grid(row=row, column=col, padx=10, pady=8, sticky=tk.EW, columnspan=2)

        button_frame.columnconfigure(0, weight=1)
        button_frame.columnconfigure(1, weight=1)

        exit_frame = ttk.Frame(main_frame, style='Main.TFrame')
        exit_frame.pack(pady=20, fill=tk.X)

        exit_btn = ttk.Button(exit_frame, text="🚪 Salir del Sistema", command=self.on_closing, style='Salir.TButton', width=25)
        exit_btn.pack(pady=10)

        footer = ttk.Label(main_frame, text="Sistema desarrollado para la gestión escolar - 2023", font=('Arial', 9), foreground='#6c757d')
        footer.pack(side=tk.BOTTOM, pady=10)

    def abrir_editar_alumno(self):
        listar_window = VentanaListar(self.connection)
        listar_window.tree.bind('<Double-1>', lambda e: self.editar_alumno_seleccionado(listar_window))

    def editar_alumno_seleccionado(self, listar_window):
        selected_item = listar_window.tree.selection()
        if not selected_item:
            messagebox.showwarning("Selección requerida", "Por favor, seleccione un alumno para editar")
            return
        item = selected_item[0]
        item_values = listar_window.tree.item(item)['values']
        item_id = item_values[0]
        listar_window.win.destroy()
        VentanaEditar(self.connection, item_id, lambda: None)

    def hacer_respaldo(self):
        try:
            respaldo = RespaldoBD(self.connection)
            respaldo.ejecutar_respaldo()
        except Exception as e:
            messagebox.showerror("Error", f"❌ Error al generar el respaldo:\n{str(e)}")

    def on_closing(self):
        if messagebox.askokcancel("Salir", "¿Está seguro que desea salir del sistema?"):
            if hasattr(self, 'connection'):
                self.connection.close()
            self.root.destroy()


if __name__ == "__main__":
    app = App()
