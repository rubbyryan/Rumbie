import tkinter as tk
import psycopg2
from datetime import datetime

class DatabaseSettingsForm(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Database Connection Settings")
        self.parent = parent
        self.host_var = tk.StringVar()
        self.port_var = tk.StringVar()
        self.dbname_var = tk.StringVar()
        self.user_var = tk.StringVar()
        self.password_var = tk.StringVar()
        self.create_widgets()

    def create_widgets(self):
        tk.Label(self, text="Host:").grid(row=0, column=0)
        tk.Entry(self, textvariable=self.host_var).grid(row=0, column=1)
        tk.Label(self, text="Port:").grid(row=1, column=0)
        tk.Entry(self, textvariable=self.port_var).grid(row=1, column=1)
        tk.Label(self, text="Database Name:").grid(row=2, column=0)
        tk.Entry(self, textvariable=self.dbname_var).grid(row=2, column=1)
        tk.Label(self, text="User:").grid(row=3, column=0)
        tk.Entry(self, textvariable=self.user_var).grid(row=3, column=1)
        tk.Label(self, text="Password:").grid(row=4, column=0)
        tk.Entry(self, textvariable=self.password_var, show="*").grid(row=4, column=1)
        tk.Button(self, text="OK", command=self.connect_to_database).grid(row=5, column=1)

    def connect_to_database(self):
        try:
            conn = psycopg2.connect(
                host=self.host_var.get(),
                port=self.port_var.get(),
                dbname=self.dbname_var.get(),
                user=self.user_var.get(),
                password=self.password_var.get()
            )
            cur = conn.cursor()
            cur.execute("SELECT NOW()")
            result = cur.fetchone()[0]
            cur.close()
            conn.close()
            tk.messagebox.showinfo("Database Time", f"The current time in the database is {result}")
        except Exception as e:
            tk.messagebox.showerror("Error", f"Failed to connect to database: {e}")

class Application(tk.Frame):
    def __init__(self, master=None):
        super().__init__(master)
        self.master = master
        self.create_widgets()

    def create_widgets(self):
        self.connect_button = tk.Button(self, text="Connect to Database", command=self.show_database_settings_form)
        self.connect_button.pack(side="top")

    def show_database_settings_form(self):
        form = DatabaseSettingsForm(self.master)

if __name__ == "__main__":
    root = tk.Tk()
    app = Application(master=root)
    app.mainloop()
