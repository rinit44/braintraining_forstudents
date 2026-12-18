#############################
# Training (Menu)
# JCY oct 23
# PRO DB PY
#############################

import tkinter as tk
import os
import geo01
import info02
import info03
import info05
import resultats
import users_screen
import auth
import session

# exercises array
a_exercise=["geo01", "info02", "info03", "info05"]
albl_image=[None, None, None, None] # label (with images) array
a_image=[None, None, None, None] # images array
a_title=[None, None, None, None] # array of title (ex: GEO01)

dict_games = {"geo01": geo01.open_window_geo_01, "info02": info02.open_window_info_02,"info03": info03.open_window_info_03 ,"info05": info05.open_window_info_05}

# call other windows (exercices)
def exercise(event,exer):
    dict_games[exer](window)


#call display_results
def display_result(event):
    resultats.open_results_window(window)
    print("display_result")

#call display_user_table
def display_user_table(event):
    if session.is_teacher():
        users_screen.open_window_user(window)


def close_child_windows():
    # fermer toutes les fenêtres ouvertes avant la déconnexion
    for child in list(window.winfo_children()):
        if isinstance(child, tk.Toplevel):
            child.destroy()


def on_login_success():
    role_label = "Prof" if session.is_teacher() else "Élève"
    lbl_session.configure(text=f"Connecté : {session.get_username()} ({role_label})")
    if session.is_teacher():
        btn_user.grid(row=1 + 2*len(a_exercise)//3, column=2)
    else:
        btn_user.grid_remove()
    window.deiconify()


def logout(event=None):
    close_child_windows()
    session.clear_user()
    window.withdraw()
    auth.open_login_window(window, on_success=on_login_success, on_cancel=window.destroy)

# Main window
window = tk.Tk()
window.title("Training, entrainement cérébral")
window.geometry("1100x900")

# color définition
rgb_color = (139, 201, 194)
hex_color = '#%02x%02x%02x' % rgb_color # translation in hexa
window.configure(bg=hex_color)
window.grid_columnconfigure((0,1,2), minsize=300, weight=1)

# Title création
lbl_title = tk.Label(window, text="TRAINING MENU", font=("Arial", 15))
lbl_title.grid(row=0, column=1,ipady=5, padx=40,pady=40)

lbl_session = tk.Label(window, text="", font=("Arial", 12, "bold"), bg=hex_color)
lbl_session.grid(row=0, column=2, padx=20, pady=20, sticky="ne")

# labels creation and positioning
for ex in range(len(a_exercise)):
    a_title[ex]=tk.Label(window, text=a_exercise[ex], font=("Arial", 15))
    a_title[ex].grid(row=1+2*(ex//3),column=ex % 3 , padx=40,pady=10) # 3 label per row

    gif_name = a_exercise[ex] + ".gif"
    base_dir = os.path.dirname(os.path.abspath(__file__))
    img_candidates = [
        os.path.join(base_dir, "..", "img", gif_name),
        os.path.join(base_dir, "img", gif_name),
        os.path.join("img", gif_name),
    ]
    img_path = next((p for p in img_candidates if os.path.exists(p)), img_candidates[0])
    a_image[ex] = tk.PhotoImage(file=img_path) # image name
    albl_image[ex] = tk.Label(window, image=a_image[ex]) # put image on label
    albl_image[ex].grid(row=2 + 2*(ex // 3), column=ex % 3, padx=40, pady=10) # 3 label per row
    albl_image[ex].bind("<Button-1>", lambda event, ex = ex :exercise(event=None, exer=a_exercise[ex])) #link to others .py
    print(a_exercise[ex])

# Buttons, display results & quit
btn_display = tk.Button(window, text="Display results", font=("Arial", 15))
btn_display.grid(row=1+ 2*len(a_exercise)//3 , column=1)
btn_display.bind("<Button-1>",lambda e: display_result(e))

btn_user = tk.Button(window, text="gestion des élèves", font=("Arial", 15))
btn_user.grid(row=1 + 2*len(a_exercise)//3, column=2)
btn_user.bind("<Button-1>", display_user_table)

btn_logout = tk.Button(window, text="Déconnexion", font=("Arial", 15), command=logout)
btn_logout.grid(row=2 + 2*len(a_exercise)//3, column=0)

btn_finish = tk.Button(window, text="Quitter", font=("Arial", 15), command=window.destroy)
btn_finish.grid(row=2+ 2*len(a_exercise)//3 , column=1,)

# Start with login screen before showing menu
window.withdraw()
auth.open_login_window(window, on_success=on_login_success, on_cancel=window.destroy)

# main loop
window.mainloop()
