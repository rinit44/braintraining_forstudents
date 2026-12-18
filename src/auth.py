import tkinter as tk
from tkinter import messagebox
import mysql.connector
import database
import session

login_window = None
register_window = None

entry_login_user = None
entry_login_pass = None

entry_reg_user = None
entry_reg_pass = None
entry_reg_confirm = None

callback_success = None
callback_close = None


def do_login(event=None):
    username = entry_login_user.get().strip()
    password = entry_login_pass.get()

    if not username or not password:
        messagebox.showwarning("Champs manquants", "Veuillez entrer votre pseudo et mot de passe.", parent=login_window)
        return

    try:
        user = database.authenticate(username, password)
    except Exception as err:
        messagebox.showerror("Erreur", f"Erreur de connexion à la base de données :\n{err}", parent=login_window)
        return

    if user is None:
        messagebox.showerror("Erreur", "Pseudo ou mot de passe incorrect.", parent=login_window)
        entry_login_pass.delete(0, tk.END)
        return

    session.set_user(user)
    login_window.destroy()
    if callback_success:
        callback_success()


def do_register(event=None):
    username = entry_reg_user.get().strip()
    password = entry_reg_pass.get()
    confirm = entry_reg_confirm.get()

    if not username or not password or not confirm:
        messagebox.showwarning("Champs manquants", "Veuillez remplir tous les champs.", parent=register_window)
        return

    if password != confirm:
        messagebox.showwarning("Erreur", "Les mots de passe ne correspondent pas.", parent=register_window)
        entry_reg_pass.delete(0, tk.END)
        entry_reg_confirm.delete(0, tk.END)
        return

    try:
        database.create_user(username, password, database.LEVEL_STUDENT)
    except mysql.connector.IntegrityError:
        messagebox.showerror("Erreur", "Ce pseudo est déjà utilisé.", parent=register_window)
        return
    except Exception as err:
        messagebox.showerror("Erreur", str(err), parent=register_window)
        return

    messagebox.showinfo("Compte créé", f"Compte {username} créé ! Vous pouvez vous connecter.", parent=register_window)
    register_window.destroy()

    # pré-remplir le pseudo sur la fenêtre de login
    if login_window is not None and login_window.winfo_exists():
        entry_login_user.delete(0, tk.END)
        entry_login_user.insert(0, username)
        entry_login_pass.delete(0, tk.END)
        entry_login_pass.focus_set()


def open_register_window():
    global register_window, entry_reg_user, entry_reg_pass, entry_reg_confirm

    register_window = tk.Toplevel(login_window)
    register_window.title("Inscription")
    register_window.geometry("380x260")
    register_window.configure(bg="#8bc9c2")
    register_window.grab_set()

    tk.Label(register_window, text="Créer un compte", font=("Arial", 14, "bold"), bg="#8bc9c2").grid(row=0, column=0, columnspan=2, pady=15)

    tk.Label(register_window, text="Pseudo :", bg="#8bc9c2", font=("Arial", 11)).grid(row=1, column=0, sticky="e", padx=10, pady=8)
    entry_reg_user = tk.Entry(register_window, font=("Arial", 11))
    entry_reg_user.grid(row=1, column=1, padx=10, pady=8)
    entry_reg_user.focus_set()

    tk.Label(register_window, text="Mot de passe :", bg="#8bc9c2", font=("Arial", 11)).grid(row=2, column=0, sticky="e", padx=10, pady=8)
    entry_reg_pass = tk.Entry(register_window, show="*", font=("Arial", 11))
    entry_reg_pass.grid(row=2, column=1, padx=10, pady=8)

    tk.Label(register_window, text="Confirmer :", bg="#8bc9c2", font=("Arial", 11)).grid(row=3, column=0, sticky="e", padx=10, pady=8)
    entry_reg_confirm = tk.Entry(register_window, show="*", font=("Arial", 11))
    entry_reg_confirm.grid(row=3, column=1, padx=10, pady=8)
    entry_reg_confirm.bind("<Return>", do_register)

    tk.Button(register_window, text="S'inscrire", command=do_register, bg="#4CAF50", fg="white", font=("Arial", 11)).grid(row=4, column=0, columnspan=2, pady=15)


def on_close_login():
    if callback_close:
        callback_close()
    else:
        login_window.destroy()


def open_login_window(parent, on_success, on_cancel=None):
    global login_window, entry_login_user, entry_login_pass, callback_success, callback_close

    callback_success = on_success
    callback_close = on_cancel

    login_window = tk.Toplevel(parent)
    login_window.title("Connexion")
    login_window.geometry("380x240")
    login_window.configure(bg="#8bc9c2")
    login_window.protocol("WM_DELETE_WINDOW", on_close_login)

    tk.Label(login_window, text="Connexion", font=("Arial", 15, "bold"), bg="#8bc9c2").grid(row=0, column=0, columnspan=2, pady=15)

    tk.Label(login_window, text="Pseudo :", bg="#8bc9c2", font=("Arial", 11)).grid(row=1, column=0, sticky="e", padx=10, pady=8)
    entry_login_user = tk.Entry(login_window, font=("Arial", 11))
    entry_login_user.grid(row=1, column=1, padx=10, pady=8)
    entry_login_user.focus_set()
    entry_login_user.bind("<Return>", do_login)

    tk.Label(login_window, text="Mot de passe :", bg="#8bc9c2", font=("Arial", 11)).grid(row=2, column=0, sticky="e", padx=10, pady=8)
    entry_login_pass = tk.Entry(login_window, show="*", font=("Arial", 11))
    entry_login_pass.grid(row=2, column=1, padx=10, pady=8)
    entry_login_pass.bind("<Return>", do_login)

    frame_btn = tk.Frame(login_window, bg="#8bc9c2")
    frame_btn.grid(row=3, column=0, columnspan=2, pady=15)

    tk.Button(frame_btn, text="Se connecter", command=do_login, bg="#4CAF50", fg="white", font=("Arial", 11)).pack(side="left", padx=10)
    tk.Button(frame_btn, text="Créer un compte", command=open_register_window, bg="#2196F3", fg="white", font=("Arial", 11)).pack(side="left", padx=10)
