import tkinter as tk
from tkinter import ttk

def open_results_window(parent):
    window_results = tk.Toplevel(parent)
    window_results.title ("Résultats")
    window_results.geometry("1500x500")

    frame_filters = tk.Frame(window_results)
    frame_filters.pack(fill="x", padx=10, pady=10)

    frame_btn = tk.Frame(window_results)
    frame_btn.pack(fill="x", padx=10, pady=10)

    tk.Label(frame_filters, text="pseudo :",).pack(side="left", padx=40)
    entry_pseudo = tk.Entry(frame_filters)
    entry_pseudo.pack(side="left", padx=20)

    tk.Label(frame_filters, text="exercice :",).pack(side="left",padx=40)
    entry_exercise = tk.Entry(frame_filters)
    entry_exercise.pack(side="left", padx=20)

    tk.Label(frame_filters, text="Date début :",).pack(side="left",padx=40)
    entry_date_start =tk.Entry(frame_filters)
    entry_date_start.pack(side="left", padx=20)

    tk.Label(frame_filters, text="Date fin:").pack(side="left", padx= 40)
    entry_date_end = tk.Entry(frame_filters)
    entry_date_end.pack(side= "left", padx= 20)

    tk.Button(frame_btn, text="Voir résultats").pack(side="left",padx=10)
    btn_results = tk.Button(frame_btn)
    btn_results.pack(side="left", padx= 5)

    columns = ("pseudo", "date_hour", "duration", "exercise", "nbok", "nbtrials", "success_rate")
    results_table = ttk.Treeview(window_results, columns=columns, show="headings")
    results_table.heading("pseudo", text="Elève")
    results_table.heading("date_hour", text="Date heure")
    results_table.heading("duration", text="Temps")
    results_table.heading("exercise", text="Exercice")
    results_table.heading("nbok", text="nb OK")
    results_table.heading("nbtrials",text="nb Total")
    results_table.heading("success_rate", text="% réussi")
    results_table.pack(fill="both", expand= True)

    results_table.insert("", tk.END, values=("Rinit","13.11.2026 15:21:30", "0:00:30", "GEO01", 3, 4, "75%"))
