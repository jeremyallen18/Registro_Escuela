import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from datetime import datetime

class VentanaEditar:
    def __init__(self, connection, alumno_id, callback_actualizar):
        self.conn = connection
        self.alumno_id = alumno_id
        self.callback_actualizar = callback_actualizar
        self.alumno_data = None
        
        # Crear ventana
        self.win = tk.Toplevel()
        self.win.title("Editar Alumno - Sistema de Gestión Escolar")
        self.win.geometry("700x800")
        self.win.configure(bg='#f5f5f5')
        self.win.resizable(True, True)
        
        # Frame principal con scrollbar
        main_frame = tk.Frame(self.win, bg='#f5f5f5')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Canvas y scrollbar
        canvas = tk.Canvas(main_frame, bg='#f5f5f5')
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        self.scrollable_frame = tk.Frame(canvas, bg='#f5f5f5')
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Título
        tk.Label(self.scrollable_frame, text="✏️ Editar Alumno", 
                font=("Arial", 16, "bold"), bg='#f5f5f5', fg='#2c3e50').pack(pady=(0, 20))
        
        # Cargar datos del alumno
        self.cargar_datos_alumno()
        
        # Si se encontraron datos, crear formulario
        if self.alumno_data:
            self.crear_formulario()
        
        # Centrar ventana
        self.center_window()
        
        # Enfocar la ventana
        self.win.focus_set()
        self.win.grab_set()

    def center_window(self):
        """Centrar la ventana en la pantalla"""
        self.win.update_idletasks()
        width = self.win.winfo_width()
        height = self.win.winfo_height()
        x = (self.win.winfo_screenwidth() // 2) - (width // 2)
        y = (self.win.winfo_screenheight() // 2) - (height // 2)
        self.win.geometry(f'{width}x{height}+{x}+{y}')

    def cargar_datos_alumno(self):
        """Cargar los datos del alumno desde la base de datos"""
        try:
            with self.conn.cursor() as cursor:
                cursor.execute("SELECT * FROM alumnos WHERE id = %s", (self.alumno_id,))
                self.alumno_data = cursor.fetchone()
                
            if not self.alumno_data:
                messagebox.showerror("Error", "No se encontró el alumno seleccionado")
                self.win.destroy()
                
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar los datos: {str(e)}")
            self.win.destroy()

    def crear_formulario(self):
        """Crear el formulario de edición"""
        # Frame para los campos
        form_frame = tk.Frame(self.scrollable_frame, bg='#f5f5f5')
        form_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Diccionario para almacenar las variables de los campos
        self.campos = {}
        
        # Campos del formulario
        campos_config = [
            ("np", "Número de Control:", "entry"),
            ("curp", "CURP:", "entry"),
            ("nombre", "Nombre completo:", "entry"),
            ("fecha_nacimiento", "Fecha de nacimiento (YYYY-MM-DD):", "entry"),
            ("sexo", "Sexo:", "combobox", ["M", "F"]),
            ("edad", "Edad:", "entry"),
            ("grado", "Grado:", "combobox", [1, 2, 3, 4, 5, 6]),
            ("escuela_procedencia", "Escuela de procedencia:", "entry"),
            ("nombre_tutor", "Nombre del tutor:", "entry"),
            ("curp_tutor", "CURP del tutor:", "entry"),
            ("sexo_tutor", "Sexo del tutor:", "combobox", ["M", "F", ""]),
            ("edad_tutor", "Edad del tutor:", "entry"),
            ("sabe_leer", "¿Sabe leer?:", "combobox", ["SI", "NO", ""]),
            ("domicilio", "Domicilio:", "entry"),
            ("correo", "Correo electrónico:", "entry"),
            ("telefono", "Teléfono:", "entry")
        ]
        
        # Crear campos del formulario
        for i, campo in enumerate(campos_config):
            campo_id, etiqueta, tipo, *opciones = campo
            
            # Frame para cada campo
            field_frame = tk.Frame(form_frame, bg='#f5f5f5')
            field_frame.pack(fill=tk.X, pady=(0, 10))
            
            # Etiqueta
            tk.Label(field_frame, text=etiqueta, bg='#f5f5f5', 
                    font=('Arial', 10), anchor='w').pack(fill=tk.X)
            
            # Campo de entrada
            if tipo == "entry":
                var = tk.StringVar(value=str(self.alumno_data[campo_id] or ""))
                entry = tk.Entry(field_frame, textvariable=var, font=('Arial', 10))
                entry.pack(fill=tk.X, pady=(5, 0))
                self.campos[campo_id] = var
                
            elif tipo == "combobox":
                var = tk.StringVar(value=str(self.alumno_data[campo_id] or ""))
                combobox = ttk.Combobox(field_frame, textvariable=var, 
                                       values=opciones[0], state="readonly",
                                       font=('Arial', 10))
                combobox.pack(fill=tk.X, pady=(5, 0))
                self.campos[campo_id] = var
        
        # Botones
        button_frame = tk.Frame(self.scrollable_frame, bg='#f5f5f5')
        button_frame.pack(fill=tk.X, pady=(20, 0))
        
        tk.Button(button_frame, text="Guardar Cambios", command=self.guardar_cambios,
                 bg='#28a745', fg='white', font=('Arial', 12), width=15).pack(side=tk.RIGHT, padx=(10, 0))
        
        tk.Button(button_frame, text="Cancelar", command=self.win.destroy,
                 bg='#6c757d', fg='white', font=('Arial', 12), width=15).pack(side=tk.RIGHT)

    def validar_campos(self):
        """Validar los campos del formulario"""
        # Validar campos obligatorios
        campos_obligatorios = {
            'np': 'Número de Control',
            'curp': 'CURP',
            'nombre': 'Nombre completo',
            'fecha_nacimiento': 'Fecha de nacimiento',
            'sexo': 'Sexo',
            'edad': 'Edad',
            'grado': 'Grado'
        }
        
        for campo, nombre in campos_obligatorios.items():
            valor = self.campos[campo].get().strip()
            if not valor:
                messagebox.showerror("Error", f"El campo '{nombre}' es obligatorio")
                return False
        
        # Validar formato de fecha
        try:
            fecha_str = self.campos['fecha_nacimiento'].get().strip()
            datetime.strptime(fecha_str, '%Y-%m-%d')
        except ValueError:
            messagebox.showerror("Error", "La fecha de nacimiento debe tener el formato YYYY-MM-DD")
            return False
        
        # Validar que edad sea un número
        try:
            edad = int(self.campos['edad'].get().strip())
            if edad <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "La edad debe ser un número válido")
            return False
        
        # Validar que grado sea un número entre 1 y 6
        try:
            grado = int(self.campos['grado'].get().strip())
            if grado < 1 or grado > 6:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "El grado debe ser un número entre 1 y 6")
            return False
        
        # Validar edad del tutor si se proporciona
        if self.campos['edad_tutor'].get().strip():
            try:
                edad_tutor = int(self.campos['edad_tutor'].get().strip())
                if edad_tutor <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Error", "La edad del tutor debe ser un número válido")
                return False
        
        return True

    def guardar_cambios(self):
        """Guardar los cambios en la base de datos"""
        if not self.validar_campos():
            return
            
        try:
            # Preparar datos para la actualización
            datos_actualizados = {}
            for campo, var in self.campos.items():
                valor = var.get().strip()
                # Convertir campos numéricos
                if campo in ['edad', 'grado', 'edad_tutor'] and valor:
                    datos_actualizados[campo] = int(valor)
                # Convertir campos vacíos a NULL
                elif not valor:
                    datos_actualizados[campo] = None
                else:
                    datos_actualizados[campo] = valor
            
            # Construir consulta SQL
            set_clause = ", ".join([f"{campo} = %s" for campo in datos_actualizados.keys()])
            valores = list(datos_actualizados.values())
            valores.append(self.alumno_id)  # Para la condición WHERE
            
            with self.conn.cursor() as cursor:
                cursor.execute(f"UPDATE alumnos SET {set_clause} WHERE id = %s", valores)
                self.conn.commit()
            
            messagebox.showinfo("Éxito", "Los datos del alumno se actualizaron correctamente")
            self.callback_actualizar()  # Actualizar la lista principal
            self.win.destroy()
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron guardar los cambios: {str(e)}")