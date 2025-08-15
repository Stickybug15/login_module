import tkinter as tk
from tkinter import messagebox
import sqlite3
import hashlib

class LoginSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Login Module")
        self.root.geometry("300x200")
        self.root.resizable(0, 0)
        
        
        self.conn = sqlite3.connect('user.db')
        self.cursor = self.conn.cursor()
        self.create_table()
        
        
        self.create_widgets()
        
        
        self.add_default_user()

    def create_table(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                password TEXT
            )
        ''')
        self.conn.commit()

    def add_default_user(self):
        #user if exists
        self.cursor.execute("SELECT * FROM users")
        if not self.cursor.fetchall():
            #default password
            hashed_password = self.hash_password("password")
            self.cursor.execute(
                "INSERT INTO users VALUES (?, ?)", 
                ("admin", hashed_password)
            )
            self.conn.commit()

    def hash_password(self, password):
        """Simple SHA-256 hashing (for demonstration purposes)"""
        return hashlib.sha256(password.encode()).hexdigest()

    def create_widgets(self):
        # Username
        tk.Label(self.root, text="Username:").place(x=20, y=30)
        self.username_entry = tk.Entry(self.root)
        self.username_entry.place(x=100, y=30)
        self.username_entry.focus()
        
        # Password
        tk.Label(self.root, text="Password:").place(x=20, y=60)
        self.password_entry = tk.Entry(self.root, show="*")
        self.password_entry.place(x=100, y=60)
        
        # Login Button
        login_btn = tk.Button(self.root, text="Login", command=self.login)
        login_btn.place(x=100, y=100, width=80)
        
        # Register Button
        register_btn = tk.Button(
            self.root, 
            text="Register", 
            command=self.show_register
        )
        register_btn.place(x=100, y=140, width=80)

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showerror("Error", "All fields are required!")
            return
            
        hashed_password = self.hash_password(password)
        
        self.cursor.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, hashed_password)
        )
        user = self.cursor.fetchone()
        
        if user:
            messagebox.showinfo("Success", f"Welcome {username}!")
            self.clear_entries()
        else:
            messagebox.showerror("Error", "Invalid credentials!")

    def show_register(self):
        register_window = tk.Toplevel(self.root)
        register_window.title("Register")
        register_window.geometry("300x200")
        register_window.resizable(0, 0)
        
        # Username
        tk.Label(register_window, text="Username:").place(x=20, y=30)
        new_user_entry = tk.Entry(register_window)
        new_user_entry.place(x=100, y=30)
        new_user_entry.focus()
        
        # Password
        tk.Label(register_window, text="Password:").place(x=20, y=60)
        new_pass_entry = tk.Entry(register_window, show="*")
        new_pass_entry.place(x=100, y=60)
        
        # Confirm Password
        tk.Label(register_window, text="Confirm Password:").place(x=20, y=90)
        confirm_pass_entry = tk.Entry(register_window, show="*")
        confirm_pass_entry.place(x=130, y=90)
        
        # Register Button
        register_btn = tk.Button(
            register_window, 
            text="Create Account",
            command=lambda: self.register_user(
                new_user_entry.get(),
                new_pass_entry.get(),
                confirm_pass_entry.get(),
                register_window
            )
        )
        register_btn.place(x=100, y=130, width=100)

    def register_user(self, username, password, confirm_password, window):
        username = username.strip()
        
        if not username or not password:
            messagebox.showerror("Error", "All fields are required!")
            return
            
        if password != confirm_password:
            messagebox.showerror("Error", "Passwords don't match!")
            return
            
        if len(password) < 4:
            messagebox.showerror("Error", "Password must be at least 4 characters!")
            return
            
        try:
            hashed_password = self.hash_password(password)
            self.cursor.execute(
                "INSERT INTO users VALUES (?, ?)",
                (username, hashed_password)
            )
            self.conn.commit()
            messagebox.showinfo("Success", "Account created successfully!")
            window.destroy()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Username already exists!")

    def clear_entries(self):
        self.username_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)

    def __del__(self):
        self.conn.close()

if __name__ == "__main__":
    root = tk.Tk()
    app = LoginSystem(root)
    root.mainloop()
