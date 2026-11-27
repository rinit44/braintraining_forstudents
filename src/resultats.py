import tkinter as tk
from tkinter import ttk

def open_results_window(parent):
    window_results = tk.Toplevel(parent)
    window_results.title ("Résultats")
    window_results.geometry("1500x500")
    window_results.configure(bg= "#8bc9c2")


    def show_results():
        pseudo = entry_pseudo.get()
        exercises = entry_exercise.get()
        print(pseudo, exercises)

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
    frame_results_table.pack(fill="x",padx=10)

    frame_title_total = tk.Frame(window_results)
    frame_title_total.pack(pady=5, padx=15)

    frame_results_total = tk.Frame(window_results)
    frame_results_total.pack(padx=20, pady=10, fill="x")

# ------------------------------- window title -------------------------------


    label_title = tk.Label(frame_title, text="TRAINING : Affichage", font=("Arial", 15))
    label_title.pack(pady=10)

# ------------------------------- the entry and label widgets at the top -------------------------------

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

# ------------------------------- the buttons below the entries and labels -------------------------------

    btn_results = tk.Button(frame_btn, text="Voir résultats", command= show_results)
    btn_results.pack(side="left", padx= 10)

    btn_filter = tk.Button(frame_btn, text="Filtrer")
    btn_filter.pack(side="left", padx= 10)

# ------------------------------- the totals heading -------------------------------
    label_total_title = tk.Label(frame_title_total, text="Total")
    label_total_title.pack(pady= 10, padx=50)

# ------------------------------- Labels and values for the total segment -------------------------------

    label_nbl = tk.Label(frame_results_total, text="NBLignes")
    label_nbl.grid(row=0, column=0, padx=20)

    label_nbl_value = tk.Label(frame_results_total, text="0")
    label_nbl_value.grid(row=1, column=0, padx=20)
    #label_nbl_value.configure(text="")

    label_time_total = tk.Label(frame_results_total, text="Temps total")
    label_time_total.grid(row=0, column=1, padx=20)

    label_time_value = tk.Label(frame_results_total)
    label_time_value.grid(row=1, column=1, padx=20)
    #label_time_value.configure(text="")

    label_nbl_ok = tk.Label(frame_results_total, text="NB ok")
    label_nbl_ok.grid(row=0, column=2, padx=20)

    label_nbl_total = tk.Label(frame_results_total, text="NB total")
    label_nbl_total.grid(row=0, column=3, padx=20)

    label_total = tk.Label(frame_results_total, text="% total")
    label_total.grid(row=0, column=4, padx=20)

# ------------------------------- score table -------------------------------

    columns = ("pseudo", "date_hour", "duration", "exercise", "nbok", "nbtrials", "success_rate")
    results_table = ttk.Treeview(frame_results_table, columns=columns, show="headings")
    for column in columns:
        results_table.column(column, anchor="center", width=100)

    results_table.heading("pseudo", text="Elève")
    results_table.heading("date_hour", text="Date heure")
    results_table.heading("duration", text="Temps")
    results_table.heading("exercise", text="Exercice")
    results_table.heading("nbok", text="nb OK")
    results_table.heading("nbtrials",text="nb Total")
    results_table.heading("success_rate", text="% réussi")
    results_table.pack(fill="both", expand= True)

# ------------------------------- fake datas -------------------------------
    
    fake_data = [
            ("Rinit","13.11.2026 15:21:30", "0:00:30", "GEO01", 3, 4, "75%"),
            ("Adar", "27.11.2026 12:17:59", "0:00:50", "info02", 0, 3, "0%"),
            ("Fred", "27.11.2026 14:05:12", "0:01:32", "GEO01", 2, 6, "33%"),
            ("Rinit", "27.11.2026 15:40:03", "0:02:07", "INFO05", 4, 5, "80%"),
        ]
    
    for row in fake_data:
        results_table.insert("", tk.END, values=row)

        
    