import tkinter as tk
from tkinter import messagebox

class VentanaActualizar:
    def __init__(self, connection):
        self.conn = connection
        self.win = tk.Toplevel()
        self.win.title("Actualizar Ciclo Escolar")
        self.win.geometry("400x200")
        self.crear_interfaz()

    def crear_interfaz(self):
        tk.Label(self.win, text="⚠️ Actualizar ciclo escolar", font=("Arial", 14)).pack(pady=20)
        tk.Label(self.win, text="Esta acción incrementará el grado de TODOS los alumnos en 1").pack(pady=10)
        tk.Button(self.win, text="Actualizar", command=self.actualizar_ciclo).pack(pady=20)

    def actualizar_ciclo(self):
        if messagebox.askyesno("Confirmar", "¿Está seguro de continuar?"):
            try:
                with self.conn.cursor() as cursor:
                    cursor.execute("UPDATE alumnos SET grado = grado + 1 WHERE grado < 12")
                    self.conn.commit()
                    messagebox.showinfo("✅ Éxito", "Ciclo escolar actualizado correctamente")
                    self.win.destroy()
            except Exception as e:
                messagebox.showerror("Error", str(e))
