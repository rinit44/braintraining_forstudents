# Training (INFO03) - conversions DEC / BIN / HEX / BCD
# PRO DB PY

import datetime
import random
import tkinter as tk
from tkinter import messagebox

import database
import session

exercise = "INFO03"
FORMATS = ["DEC", "BIN", "HEX", "BCD"]
nbtrials = 0
nbsuccess = 0
number = 0
target_format = "DEC"


def to_format(value, fmt):
    """Write a number in the given format (BCD = one 4-bit group per decimal digit)."""
    if fmt == "DEC":
        return str(value)
    if fmt == "BIN":
        return format(value, "b")
    if fmt == "HEX":
        return format(value, "X")
    return " ".join(format(int(digit), "04b") for digit in str(value))


def from_format(text, fmt):
    """Read the user's answer in the given format. Raise ValueError if invalid."""
    text = text.replace(" ", "").upper()
    if fmt == "DEC":
        return int(text)
    if fmt == "BIN":
        return int(text, 2)
    if fmt == "HEX":
        return int(text, 16)
    if len(text) == 0 or len(text) % 4 != 0:
        raise ValueError("BCD must be groups of 4 bits")
    digits = [int(text[i:i + 4], 2) for i in range(0, len(text), 4)]
    if any(digit > 9 for digit in digits):
        raise ValueError("invalid BCD digit")
    return int("".join(str(digit) for digit in digits))


def next_question(event=None):
    global number, target_format
    window_info03.configure(bg=hex_color)
    number = random.randint(0, 255)
    source_format, target_format = random.sample(FORMATS, 2)
    lbl_question.configure(text=f"{to_format(number, source_format)}  ({source_format})  →  {target_format}")
    entry_answer.delete(0, tk.END)


def test(event):
    global nbtrials, nbsuccess
    nbtrials += 1
    try:
        success = from_format(entry_answer.get(), target_format) == number
    except ValueError:
        success = False
    if success:
        nbsuccess += 1
        window_info03.configure(bg="green")
    else:
        window_info03.configure(bg="red")
    lbl_result.configure(text=f"Essais réussis : {nbsuccess} / {nbtrials}")
    window_info03.after(1000, next_question)


def save_game(event):
    pseudo = session.get_username() or entry_pseudo.get().strip()
    if not pseudo:
        messagebox.showwarning("Pseudo manquant", "Veuillez entrer un pseudo.", parent=window_info03)
        return
    duration_s = int((datetime.datetime.now() - start_date).total_seconds())
    try:
        database.insert_result(pseudo, exercise, duration_s, nbtrials, nbsuccess)
    except Exception as err:
        messagebox.showerror("Erreur", str(err), parent=window_info03)
        return
    messagebox.showinfo("Enregistré", "Résultat enregistré.", parent=window_info03)
    window_info03.destroy()


def display_timer():
    duration_s = int((datetime.datetime.now() - start_date).total_seconds())
    lbl_duration.configure(text="{:02d}:{:02d}".format(duration_s // 60, duration_s % 60))
    window_info03.after(1000, display_timer)


def open_window_info_03(window):
    global window_info03, hex_color, start_date, nbtrials, nbsuccess
    global lbl_question, lbl_result, lbl_duration, entry_answer, entry_pseudo

    nbtrials = 0
    nbsuccess = 0

    window_info03 = tk.Toplevel(window)
    window_info03.title("Conversions de bases")
    window_info03.geometry("1100x500")
    window_info03.grid_columnconfigure((0, 1, 2), minsize=150, weight=1)

    hex_color = "#8bc9c2"
    window_info03.configure(bg=hex_color)

    tk.Label(window_info03, text=exercise, font=("Arial", 15)).grid(row=0, column=0, columnspan=2, pady=20)
    lbl_duration = tk.Label(window_info03, text="00:00", font=("Arial", 15))
    lbl_duration.grid(row=0, column=2, pady=20)

    tk.Label(window_info03, text="Pseudo :", font=("Arial", 15)).grid(row=1, column=0, sticky="e", padx=5)
    entry_pseudo = tk.Entry(window_info03, font=("Arial", 15))
    if session.get_username():
        entry_pseudo.insert(0, session.get_username())
        entry_pseudo.configure(state="readonly")
    entry_pseudo.grid(row=1, column=1)
    lbl_result = tk.Label(window_info03, text="Essais réussis : 0 / 0", font=("Arial", 15))
    lbl_result.grid(row=1, column=2, padx=20)

    lbl_question = tk.Label(window_info03, text="", font=("Arial", 20))
    lbl_question.grid(row=2, column=0, columnspan=3, pady=30)

    entry_answer = tk.Entry(window_info03, font=("Arial", 20), justify="center")
    entry_answer.grid(row=3, column=0, columnspan=3, pady=10)

    btn_next = tk.Button(window_info03, text="Suivant", font=("Arial", 15), command=next_question)
    btn_next.grid(row=4, column=0, columnspan=3, pady=10)
    btn_finish = tk.Button(window_info03, text="Terminer", font=("Arial", 15))
    btn_finish.grid(row=5, column=0, columnspan=3)

    entry_answer.bind("<Return>", test)
    btn_finish.bind("<Button-1>", save_game)

    start_date = datetime.datetime.now()
    display_timer()
    next_question()