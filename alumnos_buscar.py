import tkinter as tk
from tkinter import messagebox, simpledialog

class VentanaBuscar:
    def __init__(self, connection):
        self.conn = connection
        self.win = tk.Toplevel()
        self.win.title("Buscar Alumno")
        self.win.geometry("400x400")
        self.crear_menu_busqueda()

    def crear_menu_busqueda(self):
        tk.Label(self.win, text="🔍 Buscar alumno", font=("Arial", 14)).pack(pady=10)
        opciones = [("Número de control (NP)", "np"),
                    ("CURP", "curp"),
                    ("Nombre", "nombre"),
                    ("Grado", "grado")]
        self.var_opcion = tk.StringVar(value="np")

        for texto, valor in opciones:
            tk.Radiobutton(self.win, text=texto, variable=self.var_opcion, value=valor).pack(anchor="w")

        tk.Button(self.win, text="Buscar", command=self.buscar_alumno).pack(pady=20)

    def buscar_alumno(self):
        criterio = self.var_opcion.get()
        valor = simpledialog.askstring("Entrada", f"Ingrese {criterio}:")
        if not valor:
            return

        try:
            with self.conn.cursor() as cursor:
                if criterio == "nombre":
                    sql = "SELECT * FROM alumnos WHERE nombre LIKE %s"
                    cursor.execute(sql, (f"%{valor}%",))
                else:
                    sql = f"SELECT * FROM alumnos WHERE {criterio}=%s"
                    cursor.execute(sql, (valor,))
                resultados = cursor.fetchall()

            if resultados:
                texto = ""
                for a in resultados:
                    texto += f"ID:{a['id']} | NP:{a['np']} | Nombre:{a['nombre']} | Grado:{a['grado']}\n"
                messagebox.showinfo("Resultados", texto)
            else:
                messagebox.showinfo("Resultados", "❌ No se encontraron resultados")
        except Exception as e:
            messagebox.showerror("Error", str(e))
