import database
import tkinter as tk
from tkinter import ttk, messagebox

LEVEL_NAMES = {database.LEVEL_STUDENT: "Élève", database.LEVEL_TEACHER: "Prof"}

user_window = None
user_table = None


def load_user():
    for item in user_table.get_children():
        user_table.delete(item)

    try:
        users = database.get_users()
    except Exception as err:
        messagebox.showerror("Erreur", str(err), parent=user_window)
        return

    for user in users:
        values = (user["id"], user["username"], LEVEL_NAMES.get(user["level"], user["level"]))
        user_table.insert("", tk.END, iid=str(user["id"]), values=values)


def get_selected_user():
    selection = user_table.selection()
    if not selection:
        messagebox.showwarning("Aucune sélection", "Veuillez sélectionner un élève dans le tableau.", parent=user_window)
        return None, None
    user_id = int(selection[0])
    username = str(user_table.item(selection[0], "values")[1])
    return user_id, username


def delete_selected_user():
    user_id, username = get_selected_user()
    if user_id is None:
        return

    confirm = messagebox.askyesno(
        "Confirmer la suppression",
        f"Supprimer {username} ?\n\nTous ses résultats seront aussi supprimés.",
        parent=user_window,
    )
    if not confirm:
        return

    try:
        database.delete_user(user_id)
        load_user()
    except Exception as err:
        messagebox.showerror("Erreur", f"Impossible de supprimer l'utilisateur :\n{err}", parent=user_window)


def promote_selected_user():
    user_id, username = get_selected_user()
    if user_id is None:
        return

    try:
        database.update_user(user_id, username, database.LEVEL_TEACHER)
        load_user()
    except Exception as err:
        messagebox.showerror("Erreur", str(err), parent=user_window)

LEVEL_BY_NAME = {name: level for level, name in LEVEL_NAMES.items()}


def open_create_user_window():
    create_win = tk.Toplevel(user_window)
    create_win.title("Créer un utilisateur")
    create_win.geometry("360x260")
    create_win.configure(bg="#8bc9c2")
    create_win.grab_set()

    tk.Label(create_win, text="Pseudo :", bg="#8bc9c2").grid(row=0, column=0, sticky="e", padx=10, pady=10)
    entry_username = tk.Entry(create_win)
    entry_username.grid(row=0, column=1, padx=10, pady=10)

    tk.Label(create_win, text="Mot de passe :", bg="#8bc9c2").grid(row=1, column=0, sticky="e", padx=10, pady=10)
    entry_password = tk.Entry(create_win, show="*")
    entry_password.grid(row=1, column=1, padx=10, pady=10)

    tk.Label(create_win, text="Niveau :", bg="#8bc9c2").grid(row=2, column=0, sticky="e", padx=10, pady=10)
    combo_level = ttk.Combobox(create_win, values=list(LEVEL_BY_NAME), state="readonly", width=17)
    combo_level.current(0)
    combo_level.grid(row=2, column=1, padx=10, pady=10)

    def save_new_user():
        username = entry_username.get().strip()
        password = entry_password.get()
        if not username or not password:
            messagebox.showwarning("Champs manquants", "Pseudo et mot de passe obligatoires.", parent=create_win)
            return
        try:
            database.create_user(username, password, LEVEL_BY_NAME[combo_level.get()])
        except Exception as err:
            messagebox.showerror("Erreur", str(err), parent=create_win)
            return
        create_win.destroy()
        load_user()

    tk.Button(create_win, text="Créer", command=save_new_user).grid(row=3, column=0, columnspan=2, pady=15)


def open_edit_user_window():
    user_id, username = get_selected_user()
    if user_id is None:
        return
    current_level = user_table.item(str(user_id), "values")[2]

    edit_win = tk.Toplevel(user_window)
    edit_win.title("Modifier un utilisateur")
    edit_win.geometry("420x260")
    edit_win.configure(bg="#8bc9c2")
    edit_win.grab_set()

    tk.Label(edit_win, text="Pseudo :", bg="#8bc9c2").grid(row=0, column=0, sticky="e", padx=10, pady=10)
    entry_username = tk.Entry(edit_win)
    entry_username.insert(0, username)
    entry_username.grid(row=0, column=1, padx=10, pady=10)

    tk.Label(edit_win, text="Niveau :", bg="#8bc9c2").grid(row=1, column=0, sticky="e", padx=10, pady=10)
    combo_level = ttk.Combobox(edit_win, values=list(LEVEL_BY_NAME), state="readonly", width=17)
    combo_level.set(current_level)
    combo_level.grid(row=1, column=1, padx=10, pady=10)

    tk.Label(edit_win, text="Nouveau mot de passe\n(laisser vide = inchangé) :", bg="#8bc9c2").grid(row=2, column=0, sticky="e", padx=10, pady=10)
    entry_password = tk.Entry(edit_win, show="*")
    entry_password.grid(row=2, column=1, padx=10, pady=10)

    def save_user_changes():
        new_username = entry_username.get().strip()
        new_password = entry_password.get()
        if not new_username:
            messagebox.showwarning("Pseudo manquant", "Veuillez entrer un pseudo.", parent=edit_win)
            return
        try:
            database.update_user(user_id, new_username, LEVEL_BY_NAME[combo_level.get()])
            if new_password:
                database.update_password(user_id, new_password)
        except Exception as err:
            messagebox.showerror("Erreur", str(err), parent=edit_win)
            return
        edit_win.destroy()
        load_user()

    tk.Button(edit_win, text="Enregistrer", command=save_user_changes).grid(row=3, column=0, columnspan=2, pady=15)

def open_window_user(parents):
    global user_window, user_table

    user_window = tk.Toplevel(parents)
    user_window.title("user table")
    user_window.geometry("1500x500")
    user_window.configure(bg="#8bc9c2")

    #--------------------- frame -------------------------
    frame_title = tk.Frame(user_window)
    frame_title.pack(side="top")

    frame_search = tk.Frame(user_window)
    frame_search.pack(fill="x", padx=10, pady=10)

    frame_btn = tk.Frame(frame_search)
    frame_btn.pack(fill="x", padx=10, pady=10)

    frame_user_table = tk.Frame(user_window)
    frame_user_table.pack(fill="both", expand=True, padx=10)

    #------------------------------ label ---------------------------------
    lbl_title = tk.Label(frame_title, text="USERS : Affichage", font=("Arial", 15))
    lbl_title.pack(pady=10)

    #------------------------------ tableau -------------------------------
    columns = ("ID", "username", "level")
    user_table = ttk.Treeview(frame_user_table, columns=columns, show="headings", selectmode="browse")

    for column in columns:
        user_table.column(column, anchor="center", width=100)

    user_table.heading("ID", text="numéro")
    user_table.heading("username", text="pseudo")
    user_table.heading("level", text="niveau")
    user_table.pack(fill="both", expand=True)

    #------------------------------ boutons -------------------------------
    btn_promote = tk.Button(frame_btn, text="Promouvoir prof", command=promote_selected_user, bg="#2196F3", fg="white")
    btn_promote.pack(side="left", padx=10)

    btn_delete = tk.Button(frame_btn, text="Supprimer", command=delete_selected_user, bg="#f44336", fg="white")
    btn_delete.pack(side="left", padx=10)

    btn_create = tk.Button(frame_btn, text="Créer", command=open_create_user_window, bg="#4CAF50", fg="white")
    btn_create.pack(side="left", padx=10)

    btn_edit = tk.Button(frame_btn, text="Modifier", command=open_edit_user_window, bg="#FF9800", fg="white")
    btn_edit.pack(side="left", padx=10)

    load_user()