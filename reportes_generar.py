# reportes_generar.py
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime

# Intentar importar librerías
try:
    import pandas as pd
    from docx import Document
    from docx.shared import Pt
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from fpdf import FPDF
    from openpyxl.utils import get_column_letter
    HAS_LIBRARIES = True
except ImportError:
    HAS_LIBRARIES = False
    messagebox.showwarning(
        "Advertencia",
        "Faltan librerías: instale pandas, python-docx, fpdf y openpyxl.\n\n"
        "Ejecute: pip install pandas python-docx fpdf openpyxl"
    )

class VentanaReportes:
    def __init__(self, connection):
        self.conn = connection
        self.win = tk.Toplevel()
        self.win.title("Generar Reportes - Sistema de Gestión Escolar")
        self.win.geometry("500x400")
        self.win.configure(bg='#f5f5f5')
        self.win.resizable(False, False)

        main_frame = tk.Frame(self.win, bg='#f5f5f5', padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        tk.Label(main_frame, text="📊 Generar Reportes",
                 font=("Arial", 16, "bold"), bg='#f5f5f5', fg='#2c3e50').pack(pady=(0, 20))

        options_frame = tk.Frame(main_frame, bg='#f5f5f5')
        options_frame.pack(fill=tk.X, pady=(0, 20))

        tk.Label(options_frame, text="Filtrar por grado:", bg='#f5f5f5', font=('Arial', 10)).pack(anchor=tk.W, pady=(0, 5))
        self.grado_var = tk.StringVar(value="Todos")
        grado_combo = ttk.Combobox(
            options_frame, textvariable=self.grado_var,
            values=['Todos'] + [str(i) for i in range(1, 7)],
            state="readonly", width=10, font=('Arial', 10)
        )
        grado_combo.pack(anchor=tk.W, pady=(0, 15))

        tk.Label(options_frame, text="Formato de reporte:", bg='#f5f5f5', font=('Arial', 10)).pack(anchor=tk.W, pady=(0, 5))
        self.formato_var = tk.StringVar(value="Excel")
        formato_combo = ttk.Combobox(
            options_frame, textvariable=self.formato_var,
            values=['Excel', 'PDF', 'Word'],
            state="readonly", width=10, font=('Arial', 10)
        )
        formato_combo.pack(anchor=tk.W, pady=(0, 15))

        button_frame = tk.Frame(main_frame, bg='#f5f5f5')
        button_frame.pack(fill=tk.X, pady=(20, 0))

        if HAS_LIBRARIES:
            tk.Button(button_frame, text="Generar Reporte", command=self.generar_reporte,
                      bg='#28a745', fg='white', font=('Arial', 12), width=15).pack(side=tk.RIGHT, padx=(10, 0))
        else:
            tk.Label(button_frame, text="Librerías no instaladas", bg='#f5f5f5',
                     fg='#dc3545', font=('Arial', 10)).pack(side=tk.RIGHT)

        tk.Button(button_frame, text="Cancelar", command=self.win.destroy,
                  bg='#6c757d', fg='white', font=('Arial', 12), width=15).pack(side=tk.RIGHT)

        self.center_window()
        self.win.focus_set()
        self.win.grab_set()

    def center_window(self):
        self.win.update_idletasks()
        width, height = self.win.winfo_width(), self.win.winfo_height()
        x = (self.win.winfo_screenwidth() // 2) - (width // 2)
        y = (self.win.winfo_screenheight() // 2) - (height // 2)
        self.win.geometry(f'{width}x{height}+{x}+{y}')

    def obtener_datos_alumnos(self):
        try:
            with self.conn.cursor() as cursor:
                if self.grado_var.get() == "Todos":
                    cursor.execute("SELECT * FROM alumnos ORDER BY grado, nombre")
                else:
                    cursor.execute("SELECT * FROM alumnos WHERE grado = %s ORDER BY nombre",
                                   (int(self.grado_var.get()),))
                return cursor.fetchall()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron obtener los datos: {str(e)}")
            return None

    def generar_reporte(self):
        if not HAS_LIBRARIES:
            messagebox.showerror("Error", "Librerías necesarias no instaladas")
            return

        alumnos = self.obtener_datos_alumnos()
        if not alumnos:
            messagebox.showinfo("Información", "No hay datos para generar el reporte")
            return

        file_ext = {'Excel': '.xlsx', 'PDF': '.pdf', 'Word': '.docx'}[self.formato_var.get()]
        default_name = f"reporte_alumnos_{self.grado_var.get().lower()}_{datetime.now().strftime('%Y%m%d_%H%M%S')}{file_ext}"

        file_path = filedialog.asksaveasfilename(
            defaultextension=file_ext,
            filetypes=[(f"Archivo {self.formato_var.get()}", f"*{file_ext}")],
            initialfile=default_name,
            title="Guardar reporte como"
        )
        if not file_path:
            return

        try:
            if self.formato_var.get() == "Excel":
                self.generar_excel(alumnos, file_path)
            elif self.formato_var.get() == "PDF":
                self.generar_pdf(alumnos, file_path)
            elif self.formato_var.get() == "Word":
                self.generar_word(alumnos, file_path)

            messagebox.showinfo("Éxito", f"Reporte generado exitosamente:\n{file_path}")
            self.win.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo generar el reporte: {str(e)}")

    # ================== EXCEL ==================
    def generar_excel(self, alumnos, file_path):
        if self.grado_var.get() == "Todos":
            df = pd.DataFrame(alumnos)
            column_order = ['np', 'nombre', 'grado', 'edad', 'sexo', 'fecha_nacimiento',
                            'escuela_procedencia', 'nombre_tutor', 'telefono', 'correo',
                            'domicilio', 'curp', 'curp_tutor']
            existing_columns = [c for c in column_order if c in df.columns]
            df = df[existing_columns]
            df.rename(columns={
                'np': 'Número de Control',
                'nombre': 'Nombre del Alumno',
                'grado': 'Grado',
                'edad': 'Edad',
                'sexo': 'Sexo',
                'fecha_nacimiento': 'Fecha de Nacimiento',
                'escuela_procedencia': 'Escuela de Procedencia',
                'nombre_tutor': 'Nombre del Tutor',
                'telefono': 'Teléfono',
                'correo': 'Correo Electrónico',
                'domicilio': 'Domicilio',
                'curp': 'CURP',
                'curp_tutor': 'CURP del Tutor'
            }, inplace=True)
        else:
            df = pd.DataFrame(alumnos)
            df = df[['nombre', 'curp']] if 'nombre' in df.columns and 'curp' in df.columns else pd.DataFrame()
            df.rename(columns={'nombre':'Nombre', 'curp':'CURP'}, inplace=True)

        with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
            if self.grado_var.get() == "Todos":
                for grado in sorted(df['Grado'].unique()):
                    df_grado = df[df['Grado'] == grado].sort_values('Nombre del Alumno')
                    df_grado.to_excel(writer, sheet_name=f"Grado {grado}", index=False)
                    ws = writer.sheets[f"Grado {grado}"]
                    for idx, col in enumerate(df_grado.columns):
                        max_len = max(df_grado[col].astype(str).map(len).max(), len(col)) + 2
                        ws.column_dimensions[get_column_letter(idx+1)].width = max_len
            else:
                df.sort_values('Nombre').to_excel(writer, sheet_name=f"Grado {self.grado_var.get()}", index=False)
                ws = writer.sheets[f"Grado {self.grado_var.get()}"]
                for idx, col in enumerate(df.columns):
                    max_len = max(df[col].astype(str).map(len).max(), len(col)) + 2
                    ws.column_dimensions[get_column_letter(idx+1)].width = max_len

    # ================== PDF ==================
    def generar_pdf(self, alumnos, file_path):
        pdf = FPDF(orientation='L', unit='mm', format='A4')
        pdf.set_auto_page_break(auto=True, margin=10)
        pdf.add_page()
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(0, 10, "Reporte de Alumnos", 0, 1, 'C')
        pdf.set_font("Arial", '', 11)
        pdf.cell(0, 8, f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M')}", 0, 1)
        pdf.ln(4)

        if self.grado_var.get() == "Todos":
            headers = [
                "Control", "CURP", "Nombre", "Fecha Nac.", "Sexo", "Edad", "Grado",
                "Escuela Proc.", "Tutor", "CURP Tutor", "Sexo Tutor", "Edad Tutor",
                "Sabe Leer", "Domicilio", "Correo", "Teléfono"
            ]
            col_widths = [25, 30, 50, 25, 15, 15, 15, 50, 40, 30, 15, 15, 20, 50, 40, 25]
        else:
            headers = ["Nombre", "CURP"]
            col_widths = [80, 50]

        def agregar_tabla(datos, grado=None):
            if grado:
                pdf.set_font("Arial", 'B', 12)
                pdf.cell(0, 8, f"Grado {grado}", 0, 1, 'L')
            pdf.set_font("Arial", 'B', 9)
            for i, h in enumerate(headers):
                pdf.cell(col_widths[i], 7, h, 1, 0, 'C')
            pdf.ln()
            pdf.set_font("Arial", '', 8)
            for alumno in datos:
                keys = ['nombre','curp'] if self.grado_var.get() != "Todos" else \
                       ['np','curp','nombre','fecha_nacimiento','sexo','edad','grado',
                        'escuela_procedencia','nombre_tutor','curp_tutor','sexo_tutor','edad_tutor',
                        'sabe_leer','domicilio','correo','telefono']
                for idx, key in enumerate(keys):
                    pdf.cell(col_widths[idx], 6, str(alumno.get(key, '')), 1, 0,
                             'L' if key in ['nombre','escuela_procedencia','nombre_tutor','domicilio','correo'] else 'C')
                pdf.ln()
            pdf.ln(5)

        if self.grado_var.get() == "Todos":
            grados = sorted(set([a['grado'] for a in alumnos]))
            for g in grados:
                datos_g = sorted([a for a in alumnos if a['grado']==g], key=lambda x: x['nombre'])
                agregar_tabla(datos_g, grado=g)
        else:
            agregar_tabla(sorted(alumnos, key=lambda x: x['nombre']))

        pdf.output(file_path)

    # ================== WORD ==================
    def generar_word(self, alumnos, file_path):
        doc = Document()
        title = doc.add_heading('Reporte de Alumnos', 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        doc.add_paragraph(f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M')}")
        doc.add_paragraph()

        if self.grado_var.get() == "Todos":
            headers = [
                "Control", "CURP", "Nombre", "Fecha Nac.", "Sexo", "Edad", "Grado",
                "Escuela Proc.", "Tutor", "CURP Tutor", "Sexo Tutor", "Edad Tutor",
                "Sabe Leer", "Domicilio", "Correo", "Teléfono"
            ]
        else:
            headers = ["Nombre", "CURP"]

        def agregar_tabla(datos, grado=None):
            if grado:
                doc.add_heading(f"Grado {grado}", level=2)
            table = doc.add_table(rows=1, cols=len(headers))
            table.style = 'Table Grid'
            hdr_cells = table.rows[0].cells
            for i, h in enumerate(headers):
                hdr_cells[i].text = h
                hdr_cells[i].paragraphs[0].runs[0].bold = True

            for alumno in datos:
                row = table.add_row().cells
                keys = ['nombre','curp'] if self.grado_var.get() != "Todos" else \
                       ['np','curp','nombre','fecha_nacimiento','sexo','edad','grado',
                        'escuela_procedencia','nombre_tutor','curp_tutor','sexo_tutor','edad_tutor',
                        'sabe_leer','domicilio','correo','telefono']
                for idx, key in enumerate(keys):
                    row[idx].text = str(alumno.get(key, ''))
            doc.add_paragraph()

        if self.grado_var.get() == "Todos":
            grados = sorted(set([a['grado'] for a in alumnos]))
            for g in grados:
                datos_g = sorted([a for a in alumnos if a['grado']==g], key=lambda x: x['nombre'])
                agregar_tabla(datos_g, grado=g)
        else:
            agregar_tabla(sorted(alumnos, key=lambda x: x['nombre']))

        doc.save(file_path)
