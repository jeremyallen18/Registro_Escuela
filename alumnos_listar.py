import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext

class VentanaListar:
    def __init__(self, connection):
        self.conn = connection
        self.win = tk.Toplevel()
        self.win.title("Lista de Alumnos - Sistema de Gestión Escolar")
        self.win.geometry("1200x700")
        self.win.configure(bg='#f5f5f5')
        self.win.resizable(True, True)
        
        # Frame principal
        main_frame = tk.Frame(self.win, bg='#f5f5f5')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Título
        tk.Label(main_frame, text="👥 Lista de Alumnos", 
                font=("Arial", 16, "bold"), bg='#f5f5f5', fg='#2c3e50').pack(pady=(0, 15))
        
        # Frame de controles
        controls_frame = tk.Frame(main_frame, bg='#f5f5f5')
        controls_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Búsqueda
        search_frame = tk.Frame(controls_frame, bg='#f5f5f5')
        search_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Label(search_frame, text="Buscar:", bg='#f5f5f5', font=('Arial', 9)).pack(side=tk.LEFT, padx=(0, 5))
        self.search_var = tk.StringVar()
        search_entry = tk.Entry(search_frame, textvariable=self.search_var, font=('Arial', 10), width=25)
        search_entry.pack(side=tk.LEFT, padx=(0, 10))
        search_entry.bind('<KeyRelease>', self.buscar_alumnos)
        
        # Filtro por grado
        filter_frame = tk.Frame(controls_frame, bg='#f5f5f5')
        filter_frame.pack(side=tk.RIGHT)
        tk.Label(filter_frame, text="Filtrar por grado:", bg='#f5f5f5', font=('Arial', 9)).pack(side=tk.LEFT, padx=(0, 5))
        self.grado_filter = ttk.Combobox(filter_frame, values=['Todos'] + [str(i) for i in range(1, 7)], 
                                        state="readonly", width=8, font=('Arial', 10))
        self.grado_filter.pack(side=tk.LEFT, padx=(0, 10))
        self.grado_filter.set('Todos')
        self.grado_filter.bind('<<ComboboxSelected>>', self.filtrar_por_grado)
        
        # Botón de actualizar
        tk.Button(controls_frame, text="🔄 Actualizar", command=self.actualizar_lista, 
                 bg='#17a2b8', fg='white', font=('Arial', 9), relief=tk.FLAT, padx=10).pack(side=tk.RIGHT, padx=(10, 0))
        
        # Frame para la tabla
        table_frame = tk.Frame(main_frame, bg='white', relief=tk.SUNKEN, bd=1)
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        scrollbar_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL)
        scrollbar_x = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL)
        
        self.tree = ttk.Treeview(
            table_frame,
            columns=(
                'NP', 'Nombre', 'Fecha Nac.', 'Sexo', 'Edad', 'Grado',
                'Escuela Procedencia', 'Tutor', 'CURP Tutor', 'Sabe Leer',
                'Domicilio', 'Teléfono', 'Correo'
            ),
            show='headings',
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set
        )
        
        scrollbar_y.config(command=self.tree.yview)
        scrollbar_x.config(command=self.tree.xview)
        
        column_widths = {
            'NP': 80, 'Nombre': 150, 'Fecha Nac.': 90, 'Sexo': 60,
            'Edad': 50, 'Grado': 60, 'Escuela Procedencia': 150,
            'Tutor': 150, 'CURP Tutor': 120, 'Sabe Leer': 80,
            'Domicilio': 200, 'Teléfono': 100, 'Correo': 180
        }
        
        for col in self.tree['columns']:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=column_widths.get(col, 100), minwidth=70)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Frame para estadísticas
        stats_frame = tk.Frame(main_frame, bg='#f5f5f5')
        stats_frame.pack(fill=tk.X, pady=(10, 0))
        self.stats_label = tk.Label(stats_frame, text="", bg='#f5f5f5', font=('Arial', 10), fg='#6c757d')
        self.stats_label.pack(anchor=tk.W)
        
        self.todos_los_alumnos = []
        self.actualizar_lista()
        
        # bind para doble clic
        self.tree.bind('<Double-1>', self.mostrar_detalles)
        self.center_window()

    def center_window(self):
        self.win.update_idletasks()
        width = self.win.winfo_width()
        height = self.win.winfo_height()
        x = (self.win.winfo_screenwidth() // 2) - (width // 2)
        y = (self.win.winfo_screenheight() // 2) - (height // 2)
        self.win.geometry(f'{width}x{height}+{x}+{y}')

    def actualizar_lista(self):
        try:
            for item in self.tree.get_children():
                self.tree.delete(item)
                
            with self.conn.cursor() as cursor:
                cursor.execute("SELECT * FROM alumnos ORDER BY grado, nombre")
                resultados = cursor.fetchall()

            self.todos_los_alumnos = resultados

            if resultados:
                for alumno in resultados:
                    # usamos id como iid si existe, si no usamos np
                    iid_value = str(alumno.get('id') or alumno.get('np'))
                    self.tree.insert('', 'end', iid=iid_value, values=(
                        alumno.get('np', ''),
                        alumno.get('nombre', ''),
                        alumno['fecha_nacimiento'].strftime('%Y-%m-%d') if alumno.get('fecha_nacimiento') else '',
                        alumno.get('sexo', ''),
                        alumno.get('edad', ''),
                        alumno.get('grado', ''),
                        alumno.get('escuela_procedencia', '') or '',
                        alumno.get('nombre_tutor', '') or '',
                        alumno.get('curp_tutor', '') or '',
                        "Sí" if alumno.get('sabe_leer') else "No",
                        alumno.get('domicilio', '') or '',
                        alumno.get('telefono', '') or '',
                        alumno.get('correo', '') or ''
                    ))
                self.actualizar_estadisticas(resultados)
            else:
                self.stats_label.config(text="No hay alumnos registrados")

        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar los datos: {str(e)}")

    def actualizar_estadisticas(self, resultados):
        total = len(resultados)
        por_grado = {}
        for alumno in resultados:
            grado = alumno.get('grado')
            por_grado[grado] = por_grado.get(grado, 0) + 1
        
        stats_text = f"Total: {total} alumnos | "
        stats_text += " | ".join([f"Grado {g}: {c}" for g, c in sorted(por_grado.items())])
        self.stats_label.config(text=stats_text)

    def buscar_alumnos(self, event=None):
        search_term = self.search_var.get().lower()
        if not search_term:
            self.mostrar_todos_los_alumnos()
            return
        resultados_filtrados = [
            alumno for alumno in self.todos_los_alumnos
            if any(search_term in str(valor).lower() for valor in alumno.values() if valor is not None)
        ]
        self.actualizar_vista(resultados_filtrados)

    def filtrar_por_grado(self, event=None):
        grado_seleccionado = self.grado_filter.get()
        if grado_seleccionado == 'Todos':
            self.mostrar_todos_los_alumnos()
            return
        resultados_filtrados = [a for a in self.todos_los_alumnos if str(a.get('grado')) == grado_seleccionado]
        self.actualizar_vista(resultados_filtrados)

    def mostrar_todos_los_alumnos(self):
        self.actualizar_vista(self.todos_los_alumnos)

    def actualizar_vista(self, alumnos):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for alumno in alumnos:
            iid_value = str(alumno.get('id') or alumno.get('np'))
            self.tree.insert('', 'end', iid=iid_value, values=(
                alumno.get('np', ''),
                alumno.get('nombre', ''),
                alumno['fecha_nacimiento'].strftime('%Y-%m-%d') if alumno.get('fecha_nacimiento') else '',
                alumno.get('sexo', ''),
                alumno.get('edad', ''),
                alumno.get('grado', ''),
                alumno.get('escuela_procedencia', '') or '',
                alumno.get('nombre_tutor', '') or '',
                alumno.get('curp_tutor', '') or '',
                "Sí" if alumno.get('sabe_leer') else "No",
                alumno.get('domicilio', '') or '',
                alumno.get('telefono', '') or '',
                alumno.get('correo', '') or ''
            ))
        self.actualizar_estadisticas(alumnos)

    def mostrar_detalles(self, event):
        selected = self.tree.selection()
        if not selected:
            return

        item_iid = selected[0]  # aquí tenemos el iid que pusimos al insertar
        alumno_completo = None

        # Primero intentamos encontrar por id o np usando el iid
        for a in self.todos_los_alumnos:
            if str(a.get('id')) == item_iid or str(a.get('np')) == item_iid:
                alumno_completo = a
                break

        # Fallback: intentar con los valores mostrados en la fila (por si no coincidió)
        if not alumno_completo:
            values = self.tree.item(item_iid).get('values', [])
            if values:
                np_value = values[0] if len(values) > 0 else None
                nombre_value = values[1] if len(values) > 1 else None
                for a in self.todos_los_alumnos:
                    if np_value and str(a.get('np')) == str(np_value):
                        alumno_completo = a
                        break
                    if nombre_value and str(a.get('nombre')) == str(nombre_value):
                        alumno_completo = a
                        break

        if not alumno_completo:
            messagebox.showwarning("Aviso", "No se pudo encontrar la información completa del alumno seleccionado.")
            return

        labels = {
            "np": "Número de Control",
            "nombre": "Nombre",
            "fecha_nacimiento": "Fecha de Nacimiento",
            "sexo": "Sexo",
            "edad": "Edad",
            "grado": "Grado",
            "escuela_procedencia": "Escuela de Procedencia",
            "nombre_tutor": "Tutor",
            "curp_tutor": "CURP del Tutor",
            "sabe_leer": "Sabe Leer",
            "domicilio": "Domicilio",
            "telefono": "Teléfono",
            "correo": "Correo"
        }

        detail_win = tk.Toplevel(self.win)
        detail_win.title(f"Detalles del Alumno: {alumno_completo.get('nombre', '')}")
        detail_win.geometry("500x600")
        detail_win.configure(bg='#f5f5f5')
        detail_win.resizable(False, False)
        
        main_frame = tk.Frame(detail_win, bg='#f5f5f5', padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(main_frame, text=f"📋 Detalles de {alumno_completo.get('nombre', '')}", 
                font=("Arial", 14, "bold"), bg='#f5f5f5', fg='#2c3e50').pack(pady=(0, 15))
        
        text_frame = tk.Frame(main_frame, bg='white', relief=tk.SUNKEN, bd=1)
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        text_widget = scrolledtext.ScrolledText(text_frame, wrap=tk.WORD, font=('Arial', 10))
        text_widget.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        detalles = ""
        for key, label in labels.items():
            valor = alumno_completo.get(key, "N/A")
            if key == "fecha_nacimiento" and valor:
                try:
                    valor = valor.strftime('%Y-%m-%d')
                except Exception:
                    valor = str(valor)
            if key == "sabe_leer":
                valor = "Sí" if valor else "No"
            detalles += f"{label}: {valor}\n"
        
        text_widget.insert(tk.END, detalles)
        text_widget.config(state=tk.DISABLED)
        
        tk.Button(main_frame, text="Cerrar", command=detail_win.destroy, 
                 bg='#6c757d', fg='white', font=('Arial', 10), width=10).pack(pady=15)
        
        detail_win.update_idletasks()
        width = detail_win.winfo_width()
        height = detail_win.winfo_height()
        x = (detail_win.winfo_screenwidth() // 2) - (width // 2)
        y = (detail_win.winfo_screenheight() // 2) - (height // 2)
        detail_win.geometry(f'{width}x{height}+{x}+{y}')
