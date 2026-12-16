import importlib.util
import subprocess
import sys

if importlib.util.find_spec("PIL") is None:
    subprocess.run([sys.executable, "-m", "pip", "install", "Pillow"], check=True)


from menu import Menu
import tkinter as tk
from tkinter import messagebox
from bdd import login

def se_connecter():
    pseudo = champ_pseudo.get().strip()
    if not pseudo:
        messagebox.showwarning("Attention", "Entre un pseudo.")
        return

    menu(login(pseudo))



def menu(pseudo=None):
    fenetre.withdraw()
    menu_app = Menu(fenetre, pseudo)
    menu_app.fenetre.protocol(
        "WM_DELETE_WINDOW",
        lambda: fermer_menu(menu_app)
    )


def fermer_menu(menu_app):
    menu_app.fenetre.destroy()
    fenetre.deiconify()


if __name__ == "__main__":
    fenetre = tk.Tk()
    fenetre.title("Connexion")
    fenetre.geometry("300x150")

    tk.Label(fenetre, text="Pseudo :").pack()
    champ_pseudo = tk.Entry(fenetre)
    champ_pseudo.pack()

    tk.Button(fenetre, text="Se connecter", command=se_connecter).pack()
    tk.Button(fenetre, text="Passer", command=lambda: menu()).pack()

    fenetre.mainloop()