import tkinter as tk
from tkinter import ttk, messagebox
import datetime
from datetime import date

class VentanaInsertar:
    def __init__(self, connection):
        self.conn = connection
        self.win = tk.Toplevel()
        self.win.title("Insertar Alumno - Sistema de Gestión Escolar")
        self.win.geometry("700x800")
        self.win.configure(bg='#f5f5f5')
        self.win.resizable(True, True)
        
        # Frame principal con scrollbar
        main_frame = tk.Frame(self.win, bg='#f5f5f5')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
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
        
        # Titulo
        tk.Label(self.scrollable_frame, text="📥 Insertar Nuevo Alumno", 
                font=("Arial", 16, "bold"), bg='#f5f5f5', fg='#2c3e50').pack(pady=15)
        
        self.crear_formulario()
        
        # Botones
        btn_frame = tk.Frame(self.scrollable_frame, bg='#f5f5f5')
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="Insertar", command=self.insertar_alumno, 
                 bg='#28a745', fg='white', font=('Arial', 10, 'bold'), 
                 width=12, height=1).pack(side=tk.LEFT, padx=10)
        
        tk.Button(btn_frame, text="Cancelar", command=self.win.destroy, 
                 bg='#dc3545', fg='white', font=('Arial', 10), 
                 width=12, height=1).pack(side=tk.LEFT, padx=10)
        
        # Configurar evento de tecla Enter
        self.win.bind('<Return>', lambda event: self.insertar_alumno())

    def crear_campo(self, frame, label_text, placeholder, es_obligatorio=False):
        campo_frame = tk.Frame(frame, bg='#f5f5f5')
        campo_frame.pack(fill=tk.X, pady=8)
        
        # Etiqueta
        lbl_text = label_text + (" *" if es_obligatorio else "")
        lbl = tk.Label(campo_frame, text=lbl_text, bg='#f5f5f5', 
                      font=('Arial', 9, 'bold' if es_obligatorio else 'normal'))
        lbl.pack(anchor=tk.W)
        
        # Campo de entrada
        entry = tk.Entry(campo_frame, font=('Arial', 10))
        entry.pack(fill=tk.X, pady=2, ipady=4)
        entry.insert(0, placeholder)
        
        # Eventos para placeholder
        entry.bind("<FocusIn>", lambda e: self.limpiar_placeholder(e, placeholder))
        entry.bind("<FocusOut>", lambda e: self.restaurar_placeholder(e, placeholder))
        
        return entry

    def limpiar_placeholder(self, event, placeholder):
        if event.widget.get() == placeholder:
            event.widget.delete(0, tk.END)
            event.widget.config(fg='black')

    def restaurar_placeholder(self, event, placeholder):
        if not event.widget.get():
            event.widget.insert(0, placeholder)
            event.widget.config(fg='grey')

    def crear_formulario(self):
        form_frame = tk.Frame(self.scrollable_frame, bg='#f5f5f5')
        form_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Campos obligatorios
        tk.Label(form_frame, text="Datos Obligatorios", font=('Arial', 12, 'bold'), 
                bg='#f5f5f5', fg='#2c3e50').pack(anchor=tk.W, pady=(0, 10))
        
        self.np = self.crear_campo(form_frame, "Número de Control", "Ej: 20230001", True)
        self.curp = self.crear_campo(form_frame, "CURP", "Ej: ABCDEFGH0123456789", True)
        self.nombre = self.crear_campo(form_frame, "Nombre Completo", "Apellidos y Nombre(s)", True)
        self.fecha_nac = self.crear_campo(form_frame, "Fecha de Nacimiento (YYYY-MM-DD)", "Ej: 2005-03-15", True)
        
        # Frame para sexo y edad
        sexo_edad_frame = tk.Frame(form_frame, bg='#f5f5f5')
        sexo_edad_frame.pack(fill=tk.X, pady=8)
        
        tk.Label(sexo_edad_frame, text="Sexo *", bg='#f5f5f5', font=('Arial', 9, 'bold')).pack(anchor=tk.W)
        self.sexo = ttk.Combobox(sexo_edad_frame, values=['M', 'F'], state="readonly", width=5, font=('Arial', 10))
        self.sexo.pack(side=tk.LEFT, pady=2)
        self.sexo.set('M')  # Valor por defecto
        
        tk.Label(sexo_edad_frame, text="Edad *", bg='#f5f5f5', font=('Arial', 9, 'bold')).pack(anchor=tk.W, pady=(10, 0))
        self.edad = tk.Spinbox(sexo_edad_frame, from_=5, to=25, width=5, font=('Arial', 10))
        self.edad.pack(side=tk.LEFT, padx=(20, 0), pady=2)
        
        self.grado = self.crear_campo(form_frame, "Grado", "Ej: 1", True)
        
        # Separador
        ttk.Separator(form_frame, orient='horizontal').pack(fill=tk.X, pady=20)
        
        # Campos opcionales
        tk.Label(form_frame, text="Datos Opcionales", font=('Arial', 12, 'bold'), 
                bg='#f5f5f5', fg='#2c3e50').pack(anchor=tk.W, pady=(0, 10))
        
        self.escuela_procedencia = self.crear_campo(form_frame, "Escuela de Procedencia", "Nombre de la escuela anterior")
        self.nombre_tutor = self.crear_campo(form_frame, "Nombre del Tutor", "Nombre completo del tutor")
        self.curp_tutor = self.crear_campo(form_frame, "CURP del Tutor", "CURP del tutor")
        
        # Frame para sexo y edad del tutor
        tutor_sexo_edad_frame = tk.Frame(form_frame, bg='#f5f5f5')
        tutor_sexo_edad_frame.pack(fill=tk.X, pady=8)
        
        tk.Label(tutor_sexo_edad_frame, text="Sexo del Tutor", bg='#f5f5f5', font=('Arial', 9)).pack(anchor=tk.W)
        self.sexo_tutor = ttk.Combobox(tutor_sexo_edad_frame, values=['M', 'F'], state="readonly", width=5, font=('Arial', 10))
        self.sexo_tutor.pack(side=tk.LEFT, pady=2)
        self.sexo_tutor.set('M')  # Valor por defecto
        
        tk.Label(tutor_sexo_edad_frame, text="Edad del Tutor", bg='#f5f5f5', font=('Arial', 9)).pack(anchor=tk.W, pady=(10, 0))
        self.edad_tutor = tk.Spinbox(tutor_sexo_edad_frame, from_=18, to=80, width=5, font=('Arial', 10))
        self.edad_tutor.pack(side=tk.LEFT, padx=(20, 0), pady=2)
        
        # Frame para sabe leer
        sabe_leer_frame = tk.Frame(form_frame, bg='#f5f5f5')
        sabe_leer_frame.pack(fill=tk.X, pady=8)
        
        tk.Label(sabe_leer_frame, text="¿Sabe leer?", bg='#f5f5f5', font=('Arial', 9)).pack(anchor=tk.W)
        self.sabe_leer = ttk.Combobox(sabe_leer_frame, values=['SI', 'NO'], state="readonly", width=5, font=('Arial', 10))
        self.sabe_leer.pack(side=tk.LEFT, pady=2)
        self.sabe_leer.set('SI')  # Valor por defecto
        
        self.domicilio = self.crear_campo(form_frame, "Domicilio", "Dirección completa")
        self.correo = self.crear_campo(form_frame, "Correo Electrónico", "ejemplo@correo.com")
        self.telefono = self.crear_campo(form_frame, "Teléfono", "10 dígitos")

    def validar_campos(self):
        campos_obligatorios = [
            (self.np, "Número de Control"),
            (self.curp, "CURP"),
            (self.nombre, "Nombre"),
            (self.fecha_nac, "Fecha de Nacimiento"),
            (self.edad, "Edad"),
            (self.grado, "Grado")
        ]
        
        for campo, nombre in campos_obligatorios:
            valor = campo.get().strip()
            if valor == campo.placeholder if hasattr(campo, 'placeholder') else not valor:
                messagebox.showerror("Error", f"El campo {nombre} es obligatorio")
                campo.focus_set()
                return False
        
        # Validar formato de fecha
        try:
            fecha_str = self.fecha_nac.get().strip()
            if fecha_str != "Ej: 2005-03-15":  # Si no es el placeholder
                datetime.datetime.strptime(fecha_str, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Error", "Formato de fecha incorrecto. Use YYYY-MM-DD")
            self.fecha_nac.focus_set()
            return False
            
        # Validar CURP (aproximadamente 18 caracteres)
        curp = self.curp.get().strip()
        if len(curp) != 18 and curp != "Ej: ABCDEFGH0123456789":
            messagebox.showerror("Error", "La CURP debe tener 18 caracteres")
            self.curp.focus_set()
            return False
            
        return True

    def insertar_alumno(self):
        if not self.validar_campos():
            return
            
        try:
            # Obtener valores de los campos
            np = self.np.get().strip()
            curp = self.curp.get().strip()
            nombre = self.nombre.get().strip()
            fecha_nac = datetime.datetime.strptime(self.fecha_nac.get().strip(), "%Y-%m-%d").date()
            sexo = self.sexo.get().strip()
            edad = int(self.edad.get().strip())
            grado = int(self.grado.get().strip())
            
            # Campos opcionales
            escuela_procedencia = self.escuela_procedencia.get().strip()
            escuela_procedencia = None if escuela_procedencia == "Nombre de la escuela anterior" else escuela_procedencia
            
            nombre_tutor = self.nombre_tutor.get().strip()
            nombre_tutor = None if nombre_tutor == "Nombre completo del tutor" else nombre_tutor
            
            curp_tutor = self.curp_tutor.get().strip()
            curp_tutor = None if curp_tutor == "CURP del tutor" else curp_tutor
            
            sexo_tutor = self.sexo_tutor.get().strip()
            sexo_tutor = None if sexo_tutor == "" else sexo_tutor
            
            edad_tutor_str = self.edad_tutor.get().strip()
            edad_tutor = int(edad_tutor_str) if edad_tutor_str and edad_tutor_str.isdigit() else None
            
            sabe_leer = self.sabe_leer.get().strip()
            sabe_leer = None if sabe_leer == "" else sabe_leer
            
            domicilio = self.domicilio.get().strip()
            domicilio = None if domicilio == "Dirección completa" else domicilio
            
            correo = self.correo.get().strip()
            correo = None if correo == "ejemplo@correo.com" else correo
            
            telefono = self.telefono.get().strip()
            telefono = None if telefono == "10 dígitos" else telefono

            with self.conn.cursor() as cursor:
                sql = """INSERT INTO alumnos 
                (np, curp, nombre, fecha_nacimiento, sexo, edad, grado, 
                 escuela_procedencia, nombre_tutor, curp_tutor, sexo_tutor, edad_tutor, 
                 sabe_leer, domicilio, correo, telefono) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""
                
                cursor.execute(sql, (
                    np, curp, nombre, fecha_nac, sexo, edad, grado,
                    escuela_procedencia, nombre_tutor, curp_tutor, sexo_tutor, edad_tutor,
                    sabe_leer, domicilio, correo, telefono
                ))
                
                self.conn.commit()
                messagebox.showinfo("✅ Éxito", f"Alumno {nombre} insertado correctamente")
                self.win.destroy()
                
        except Exception as e:
            messagebox.showerror("❌ Error", f"Error al insertar alumno: {str(e)}")

# Agregar atributo placeholder a los Entry widgets para facilitar el manejo
def add_placeholder_attribute(entry_widget, placeholder):
    entry_widget.placeholder = placeholder
    entry_widget.config(fg='grey')

# Aplicar el atributo placeholder a los métodos de creación de campos
original_crear_campo = VentanaInsertar.crear_campo

def crear_campo_con_placeholder(self, frame, label_text, placeholder, es_obligatorio=False):
    entry = original_crear_campo(self, frame, label_text, placeholder, es_obligatorio)
    add_placeholder_attribute(entry, placeholder)
    return entry

VentanaInsertar.crear_campo = crear_campo_con_placeholder