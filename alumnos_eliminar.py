import tkinter as tk
from tkinter import messagebox, simpledialog

class VentanaEliminar:
    def __init__(self, connection):
        self.conn = connection
        self.win = tk.Toplevel()
        self.win.title("Eliminar Alumno")
        self.win.geometry("400x200")
        self.eliminar_alumno()

    def eliminar_alumno(self):
        id_alumno = simpledialog.askstring("ID Alumno", "Ingrese ID del alumno a eliminar:")
        if not id_alumno or not id_alumno.isdigit():
            messagebox.showerror("Error", "ID inválido")
            self.win.destroy()
            return

        try:
            with self.conn.cursor() as cursor:
                cursor.execute("SELECT nombre FROM alumnos WHERE id=%s", (id_alumno,))
                alumno = cursor.fetchone()
            if not alumno:
                messagebox.showerror("Error", "Alumno no encontrado")
                self.win.destroy()
                return

            if messagebox.askyesno("Confirmar", f"¿Eliminar a {alumno['nombre']}?"):
                with self.conn.cursor() as cursor:
                    cursor.execute("DELETE FROM alumnos WHERE id=%s", (id_alumno,))
                    self.conn.commit()
                messagebox.showinfo("✅ Éxito", "Alumno eliminado correctamente")
                self.win.destroy()
            else:
                self.win.destroy()
        except Exception as e:
            messagebox.showerror("Error", str(e))
