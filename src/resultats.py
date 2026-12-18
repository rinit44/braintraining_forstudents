import tkinter as tk
from tkinter import ttk, messagebox
import datetime
import database
import session

# ------------------------------- global variables -------------------------------
# main results window
window_results = None
results_table = None

# filter entries
entry_pseudo = None
entry_exercise = None
entry_date_start = None
entry_date_end = None

# totals labels
label_nbl_value = None
label_time_value = None
label_ok_value = None
label_trials_value = None
label_rate_value = None

# edit window
edit_win = None
edit_result_id = None
entry_dur = None
entry_ok = None
entry_trials = None

# create window
create_win = None
entry_new_pseudo = None
combo_exercise = None
entry_new_dur = None
entry_new_ok = None
entry_new_trials = None
entry_new_date = None

#pagination
PAGE_SIZE = 20
current_page = 0
label_page = None


# ------------------------------- helpers -------------------------------
def _parse_date_input(date_str):
    """Parse a date string (YYYY-MM-DD or DD.MM.YYYY) into YYYY-MM-DD, or None if empty."""
    date_str = date_str.strip()
    if not date_str:
        return None
    for fmt in ("%Y-%m-%d", "%d.%m.%Y", "%d/%m/%Y"):
        try:
            return datetime.datetime.strptime(date_str, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    raise ValueError(f"Format de date invalide : '{date_str}' (utilisez AAAA-MM-JJ ou JJ.MM.AAAA)")


def _parse_datetime_input(date_str):
    date_str = date_str.strip()
    if not date_str:
        return None
    for fmt in (
        "%Y-%m-%d %H:%M:%S",
        "%d.%m.%Y %H:%M:%S",
        "%d/%m/%Y %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%d.%m.%Y %H:%M",
        "%Y-%m-%d",
        "%d.%m.%Y",
        "%d/%m/%Y",
    ):
        try:
            return datetime.datetime.strptime(date_str, fmt).strftime("%Y-%m-%d %H:%M:%S")
        except ValueError:
            continue
    raise ValueError(f"Format de date invalide : '{date_str}' (ex: 18.12.2026 ou 2026-12-18 14:30)")


def _parse_duration_to_seconds(duration_str):
    """Convert 'm:ss' or integer seconds string to total seconds."""
    if ":" in duration_str:
        parts = duration_str.split(":")
        return int(parts[0]) * 60 + int(parts[1])
    return int(duration_str)


def _validate_result_fields(duration_str, nb_ok_str, nb_trials_str):
    """Validate and return (duration_s, nb_ok, nb_trials) integers or raise ValueError."""
    try:
        duration_s = int(duration_str.strip())
        nb_ok = int(nb_ok_str.strip())
        nb_trials = int(nb_trials_str.strip())
    except ValueError:
        raise ValueError("La durée, nb OK et nb Total doivent être des nombres entiers.")

    if duration_s < 0:
        raise ValueError("La durée doit être supérieure ou égale à 0.")
    if nb_trials < 0:
        raise ValueError("Le nombre d'essais (nb Total) doit être supérieur ou égal à 0.")
    if nb_ok < 0 or nb_ok > nb_trials:
        raise ValueError("nb OK doit être compris entre 0 et nb Total.")

    return duration_s, nb_ok, nb_trials


# ------------------------------- data loading -------------------------------
def load_results():
    global current_page
    for item in results_table.get_children():
        results_table.delete(item)

    try:
        date_start = _parse_date_input(entry_date_start.get())
        date_end = _parse_date_input(entry_date_end.get())
        if session.is_teacher():
            username_filter = entry_pseudo.get().strip() or None
            exact_username = False
        else:
            username_filter = session.get_username()
            exact_username = True

        filters = {
            "username": username_filter,
            "exercise_code": entry_exercise.get().strip() or None,
            "date_start": date_start,
            "date_end": date_end,
            "exact_username": exact_username,
        }
        # totals (COUNT/SUM) computed by SQL on all filtered results
        totals = database.get_totals(**filters)

        total_pages = max(1, (totals["nb_lines"] + PAGE_SIZE - 1) // PAGE_SIZE)
        current_page = min(current_page, total_pages - 1)

        # only the rows of the current page (LIMIT/OFFSET in SQL)
        rows = database.get_results(**filters, limit=PAGE_SIZE, offset=current_page * PAGE_SIZE)
    except Exception as err:
        messagebox.showerror("Erreur", str(err), parent=window_results)
        return

    total_duration = totals["duration"]
    total_ok = totals["nb_ok"]
    total_trials = totals["nb_trials"]

    for row in rows:
        rate = f"{round(row['nb_ok'] / row['nb_trials'] * 100)}%" if row["nb_trials"] > 0 else "0%"
        date_str = row["date_hour"].strftime("%d.%m.%Y %H:%M:%S")
        values = (
            row["username"],
            date_str,
            database.format_duration(row["duration"]),
            row["exercise"],
            row["nb_ok"],
            row["nb_trials"],
            rate,
        )
        results_table.insert("", tk.END, iid=str(row["id"]), values=values)

    total_rate = f"{round(total_ok / total_trials * 100)}%" if total_trials > 0 else "0%"
    label_nbl_value.configure(text=str(totals["nb_lines"]))
    label_time_value.configure(text=database.format_duration(total_duration))
    label_ok_value.configure(text=str(total_ok))
    label_trials_value.configure(text=str(total_trials))
    label_rate_value.configure(text=total_rate)
    label_page.configure(text=f"Page {current_page + 1} / {total_pages}")


def search():
    global current_page
    current_page = 0
    load_results()


def previous_page():
    global current_page
    if current_page > 0:
        current_page -= 1
        load_results()


def next_page():
    global current_page
    current_page += 1
    load_results()


def reset_filters():
    if session.is_teacher():
        entry_pseudo.delete(0, tk.END)
    entry_exercise.delete(0, tk.END)
    entry_date_start.delete(0, tk.END)
    entry_date_end.delete(0, tk.END)
    search()


# ------------------------------- CRUD actions (Arda) -------------------------------
def get_selected_item():
    selection = results_table.selection()
    if not selection:
        messagebox.showwarning("Aucune sélection", "Veuillez sélectionner une ligne dans le tableau.", parent=window_results)
        return None, None
    item_id = selection[0]
    values = results_table.item(item_id, "values")
    return int(item_id), values


def delete_selected_result():
    if not session.is_teacher():
        messagebox.showerror("Accès refusé", "Seuls les professeurs peuvent supprimer des résultats.", parent=window_results)
        return
    result_id, values = get_selected_item()
    if result_id is None:
        return

    confirm = messagebox.askyesno(
        "Confirmer la suppression",
        f"Voulez-vous vraiment supprimer ce résultat ?\n\n"
        f"Élève : {values[0]}\nExercice : {values[3]}\nDate : {values[1]}\nScore : {values[4]}/{values[5]}",
        parent=window_results,
    )
    if not confirm:
        return

    try:
        database.delete_result(result_id)
        load_results()
        messagebox.showinfo("Supprimé", "Le résultat a bien été supprimé.", parent=window_results)
    except Exception as err:
        messagebox.showerror("Erreur", f"Impossible de supprimer le résultat :\n{err}", parent=window_results)


def save_changes():
    try:
        duration_s, nb_ok, nb_trials = _validate_result_fields(
            entry_dur.get(), entry_ok.get(), entry_trials.get()
        )
        database.update_result(edit_result_id, duration_s, nb_trials, nb_ok)
        edit_win.destroy()
        load_results()
        messagebox.showinfo("Modifié", "Le résultat a bien été mis à jour.", parent=window_results)
    except Exception as err:
        messagebox.showerror("Erreur", str(err), parent=edit_win)


def open_edit_window():
    global edit_win, edit_result_id, entry_dur, entry_ok, entry_trials

    if not session.is_teacher():
        messagebox.showerror("Accès refusé", "Seuls les professeurs peuvent modifier des résultats.", parent=window_results)
        return

    result_id, values = get_selected_item()
    if result_id is None:
        return
    edit_result_id = result_id

    edit_win = tk.Toplevel(window_results)
    edit_win.title("Modifier un résultat")
    edit_win.geometry("360x260")
    edit_win.configure(bg="#8bc9c2")
    edit_win.grab_set()

    tk.Label(edit_win, text=f"Élève : {values[0]}  |  Exercice : {values[3]}", bg="#8bc9c2", font=("Arial", 10, "bold")).grid(row=0, column=0, columnspan=2, pady=12, padx=10)

    tk.Label(edit_win, text="Durée (secondes) :", bg="#8bc9c2").grid(row=1, column=0, sticky="e", padx=10, pady=6)
    entry_dur = tk.Entry(edit_win)
    entry_dur.insert(0, str(_parse_duration_to_seconds(str(values[2]))))
    entry_dur.grid(row=1, column=1, padx=10, pady=6)

    tk.Label(edit_win, text="nb OK :", bg="#8bc9c2").grid(row=2, column=0, sticky="e", padx=10, pady=6)
    entry_ok = tk.Entry(edit_win)
    entry_ok.insert(0, str(values[4]))
    entry_ok.grid(row=2, column=1, padx=10, pady=6)

    tk.Label(edit_win, text="nb Total :", bg="#8bc9c2").grid(row=3, column=0, sticky="e", padx=10, pady=6)
    entry_trials = tk.Entry(edit_win)
    entry_trials.insert(0, str(values[5]))
    entry_trials.grid(row=3, column=1, padx=10, pady=6)

    tk.Button(edit_win, text="Enregistrer", command=save_changes).grid(row=4, column=0, columnspan=2, pady=15)


def save_new_result():
    pseudo = entry_new_pseudo.get().strip()
    exercise_code = combo_exercise.get().strip()
    if not pseudo:
        messagebox.showwarning("Pseudo manquant", "Veuillez entrer un pseudo.", parent=create_win)
        return
    if not exercise_code:
        messagebox.showwarning("Exercice manquant", "Veuillez choisir un exercice.", parent=create_win)
        return

    try:
        date_hour = _parse_datetime_input(entry_new_date.get())
        duration_s, nb_ok, nb_trials = _validate_result_fields(
            entry_new_dur.get(), entry_new_ok.get(), entry_new_trials.get()
        )
        database.insert_result(pseudo, exercise_code, duration_s, nb_trials, nb_ok, date_hour=date_hour)
        create_win.destroy()
        load_results()
        messagebox.showinfo("Créé", "Le résultat a bien été ajouté.", parent=window_results)
    except Exception as err:
        messagebox.showerror("Erreur", str(err), parent=create_win)


def open_create_window():
    global create_win, entry_new_pseudo, combo_exercise, entry_new_dur, entry_new_ok, entry_new_trials, entry_new_date

    if not session.is_teacher():
        messagebox.showerror("Accès refusé", "Seuls les professeurs peuvent créer des résultats.", parent=window_results)
        return

    create_win = tk.Toplevel(window_results)
    create_win.title("Créer un résultat")
    create_win.geometry("380x340")
    create_win.configure(bg="#8bc9c2")
    create_win.grab_set()

    try:
        exercise_codes = database.get_exercise_codes()
    except Exception as err:
        messagebox.showerror("Erreur", f"Impossible de charger les exercices :\n{err}", parent=create_win)
        create_win.destroy()
        return

    tk.Label(create_win, text="Nouveau résultat", bg="#8bc9c2", font=("Arial", 11, "bold")).grid(row=0, column=0, columnspan=2, pady=10)

    tk.Label(create_win, text="Pseudo :", bg="#8bc9c2").grid(row=1, column=0, sticky="e", padx=10, pady=6)
    entry_new_pseudo = tk.Entry(create_win)
    entry_new_pseudo.grid(row=1, column=1, padx=10, pady=6)

    tk.Label(create_win, text="Exercice :", bg="#8bc9c2").grid(row=2, column=0, sticky="e", padx=10, pady=6)
    combo_exercise = ttk.Combobox(create_win, values=exercise_codes, state="readonly", width=17)
    if exercise_codes:
        combo_exercise.current(0)
    combo_exercise.grid(row=2, column=1, padx=10, pady=6)

    tk.Label(create_win, text="Durée (secondes) :", bg="#8bc9c2").grid(row=3, column=0, sticky="e", padx=10, pady=6)
    entry_new_dur = tk.Entry(create_win)
    entry_new_dur.grid(row=3, column=1, padx=10, pady=6)

    tk.Label(create_win, text="nb OK :", bg="#8bc9c2").grid(row=4, column=0, sticky="e", padx=10, pady=6)
    entry_new_ok = tk.Entry(create_win)
    entry_new_ok.grid(row=4, column=1, padx=10, pady=6)

    tk.Label(create_win, text="nb Total :", bg="#8bc9c2").grid(row=5, column=0, sticky="e", padx=10, pady=6)
    entry_new_trials = tk.Entry(create_win)
    entry_new_trials.grid(row=5, column=1, padx=10, pady=6)

    tk.Label(create_win, text="Date :", bg="#8bc9c2").grid(row=6, column=0, sticky="e", padx=10, pady=6)
    entry_new_date = tk.Entry(create_win)
    entry_new_date.insert(0, datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S"))
    entry_new_date.grid(row=6, column=1, padx=10, pady=6)

    tk.Button(create_win, text="Créer", command=save_new_result).grid(row=7, column=0, columnspan=2, pady=15)

# ------------------------------- main window -------------------------------
def open_results_window(parent):
    global window_results, results_table, current_page
    global entry_pseudo, entry_exercise, entry_date_start, entry_date_end
    global label_nbl_value, label_time_value, label_ok_value, label_trials_value, label_rate_value, label_page

    current_page = 0

    window_results = tk.Toplevel(parent)
    window_results.title("Résultats")
    window_results.geometry("1500x550")
    window_results.configure(bg="#8bc9c2")

    # ------------------------------- all the frames -------------------------------
    frame_title = tk.Frame(window_results)
    frame_title.pack(side="top")

    frame_search = tk.Frame(window_results)
    frame_search.pack(fill="x", padx=10, pady=10)

    frame_filters = tk.Frame(frame_search)
    frame_filters.pack(fill="x", padx=10, pady=10)

    frame_btn = tk.Frame(frame_search)
    frame_btn.pack(fill="x", padx=10, pady=10)

    frame_results_table = tk.Frame(window_results)
    frame_results_table.pack(fill="both", expand=True, padx=10)

    frame_title_total = tk.Frame(window_results)
    frame_title_total.pack(pady=5, padx=15)

    frame_results_total = tk.Frame(window_results)
    frame_results_total.pack(padx=20, pady=10, fill="x")

    frame_pagination = tk.Frame(window_results)
    frame_pagination.pack(pady=5)

    # ------------------------------- window title -------------------------------
    label_title = tk.Label(frame_title, text="TRAINING : Affichage", font=("Arial", 15))
    label_title.pack(pady=10)

    # ------------------------------- filter entries -------------------------------
    tk.Label(frame_filters, text="Pseudo :").pack(side="left", padx=20)
    entry_pseudo = tk.Entry(frame_filters)
    if not session.is_teacher() and session.get_username():
        entry_pseudo.insert(0, session.get_username())
        entry_pseudo.configure(state="readonly")
    entry_pseudo.pack(side="left", padx=10)

    tk.Label(frame_filters, text="Exercice :").pack(side="left", padx=20)
    entry_exercise = tk.Entry(frame_filters)
    entry_exercise.pack(side="left", padx=10)

    tk.Label(frame_filters, text="Date début :").pack(side="left", padx=20)
    entry_date_start = tk.Entry(frame_filters)
    entry_date_start.pack(side="left", padx=10)

    tk.Label(frame_filters, text="Date fin :").pack(side="left", padx=20)
    entry_date_end = tk.Entry(frame_filters)
    entry_date_end.pack(side="left", padx=10)

    # ------------------------------- score table -------------------------------
    columns = ("pseudo", "date_hour", "duration", "exercise", "nbok", "nbtrials", "success_rate")
    results_table = ttk.Treeview(frame_results_table, columns=columns, show="headings", selectmode="browse")
    for column in columns:
        results_table.column(column, anchor="center", width=100)

    results_table.heading("pseudo", text="Elève")
    results_table.heading("date_hour", text="Date heure")
    results_table.heading("duration", text="Temps")
    results_table.heading("exercise", text="Exercice")
    results_table.heading("nbok", text="nb OK")
    results_table.heading("nbtrials", text="nb Total")
    results_table.heading("success_rate", text="% réussi")
    results_table.pack(fill="both", expand=True)

    # ------------------------------- totals section -------------------------------
    label_total_title = tk.Label(frame_title_total, text="Total", font=("Arial", 11, "bold"))
    label_total_title.pack(pady=5, padx=50)

    tk.Label(frame_results_total, text="NBLignes").grid(row=0, column=0, padx=20)
    label_nbl_value = tk.Label(frame_results_total, text="0")
    label_nbl_value.grid(row=1, column=0, padx=20)

    tk.Label(frame_results_total, text="Temps total").grid(row=0, column=1, padx=20)
    label_time_value = tk.Label(frame_results_total, text="0:00")
    label_time_value.grid(row=1, column=1, padx=20)

    tk.Label(frame_results_total, text="NB ok").grid(row=0, column=2, padx=20)
    label_ok_value = tk.Label(frame_results_total, text="0")
    label_ok_value.grid(row=1, column=2, padx=20)

    tk.Label(frame_results_total, text="NB total").grid(row=0, column=3, padx=20)
    label_trials_value = tk.Label(frame_results_total, text="0")
    label_trials_value.grid(row=1, column=3, padx=20)

    tk.Label(frame_results_total, text="% total").grid(row=0, column=4, padx=20)
    label_rate_value = tk.Label(frame_results_total, text="0%")
    label_rate_value.grid(row=1, column=4, padx=20)

    # ------------------------------- buttons -------------------------------
    btn_results = tk.Button(frame_btn, text="Voir résultats", command=search)
    btn_results.pack(side="left", padx=10)

    btn_reset = tk.Button(frame_btn, text="Réinitialiser", command=reset_filters)
    btn_reset.pack(side="left", padx=10)

    if session.is_teacher():
        btn_create = tk.Button(frame_btn, text="Créer", command=open_create_window, bg="#4CAF50", fg="white")
        btn_create.pack(side="right", padx=10)

        btn_edit = tk.Button(frame_btn, text="Modifier", command=open_edit_window, bg="#2196F3", fg="white")
        btn_edit.pack(side="right", padx=10)

        btn_delete = tk.Button(frame_btn, text="Supprimer", command=delete_selected_result, bg="#f44336", fg="white")
        btn_delete.pack(side="right", padx=10)

    btn_previous = tk.Button(frame_pagination, text="Précédent", command=previous_page)
    btn_previous.pack(side="left", padx=10)

    label_page = tk.Label(frame_pagination, text="Page 1 / 1")
    label_page.pack(side="left", padx=10)

    btn_next = tk.Button(frame_pagination, text="Suivant", command=next_page)
    btn_next.pack(side="left", padx=10)

    # Load real data on open
    load_results()