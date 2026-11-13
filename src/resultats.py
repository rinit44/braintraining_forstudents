import tkinter as tk
from tkinter import ttk

def open_results_window(parents):
    window_results = tk.Toplevel(parents)
    window_results.title ("Résultats")
    window_results.geometry("1500x500")

    frame_filters = tk.Frame(window_results)
    frame_filters.pack(fill="x", padx=10, pady=10)

    tk.Label(frame_filters, text="pseudo :",).pack(side="left", padx=5)
    entry_pseudo = tk.Entry(frame_filters)
    entry_pseudo.pack(side="left", padx=5)

    columns = ("pseudo", "date_hour", "duration", "exercise", "nbok", "nbtrials", "sucess_rate")
    results_table = ttk.Treeview(window_results, columns=columns, show="headings")
    results_table.heading("pseudo", text="Elève")
    results_table.heading("date_hour", text="Date heure")
    results_table.heading("duration", text="Temps")
    results_table.heading("exercise", text="Exercice")
    results_table.heading("nbok", text="nb OK")
    results_table.heading("nbtrials",text="nb Total")
    results_table.heading("sucess_rate", text="% réussi")
    results_table.pack(fill="both", expand= True)

    results_table.insert("", tk.END, values=("Rinit","13.11.2026 15:21:30", "0:00:30", "GEO01", 3, 4, "75%"))
