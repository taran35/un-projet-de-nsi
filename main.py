import importlib.util
import subprocess
import sys

if importlib.util.find_spec("PIL") is None:
    subprocess.run([sys.executable, "-m", "pip", "install", "Pillow"], check=True)


from menu import Menu
import tkinter as tk
from tkinter import Image, messagebox
from bdd import login
from pathlib import Path
from PIL import Image, ImageTk

image_fond = None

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


def redimensionner_fond(event):
    """
    Redimensionne l'image de fond lorsque la fenêtre est redimensionnée.
    """
    global image_fond
    if event.width > 1 and event.height > 1:
        image = image_fond_source.resize(
            (event.width, event.height),
            Image.Resampling.LANCZOS
        )
        image_fond = ImageTk.PhotoImage(image)
        canvas.itemconfigure(image_fond_item, image=image_fond)

if __name__ == "__main__":
    fenetre = tk.Tk()
    fenetre.title("Connexion")
    fenetre.geometry("700x420")
    fenetre.minsize(520, 360)

    # <------------------------- BACKGROUND IMAGE ------------------------->
    chemin_fond = Path(__file__).resolve().parent / "assets" / "menu_bg.png"
    image_fond_source = Image.open(chemin_fond)

    canvas = tk.Canvas(
        fenetre,
        bd=0,
        highlightthickness=0
    )
    canvas.place(x=0, y=0, relwidth=1, relheight=1)
    fenetre.tk.call("lower", str(canvas))

    image_fond_item = canvas.create_image(0, 0, anchor=tk.NW)
    canvas.bind("<Configure>", redimensionner_fond)

    couleur_carte = "#132940"
    panneau_connexion = tk.Frame(
        fenetre,
        bg=couleur_carte,
        padx=36,
        pady=30,
        highlightthickness=1,
        highlightbackground="#52708a"
    )
    panneau_connexion.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

    tk.Label(
        panneau_connexion,
        text="Bienvenue",
        font=("Segoe UI", 22, "bold"),
        fg="white",
        bg=couleur_carte
    ).pack(pady=(0, 4))
    tk.Label(
        panneau_connexion,
        text="Entre ton pseudo pour commencer",
        font=("Segoe UI", 10),
        fg="#cbd5e1",
        bg=couleur_carte
    ).pack(pady=(0, 22))
    tk.Label(
        panneau_connexion,
        text="Pseudo",
        font=("Segoe UI", 10, "bold"),
        fg="#e2e8f0",
        bg=couleur_carte,
        anchor="w"
    ).pack(fill=tk.X, pady=(0, 7))

    champ_pseudo = tk.Entry(
        panneau_connexion,
        font=("Segoe UI", 12),
        fg="#0f172a",
        bg="#f8fafc",
        insertbackground="#0f172a",
        relief=tk.FLAT,
        bd=0
    )
    champ_pseudo.pack(fill=tk.X, ipady=8, pady=(0, 20))

    cadre_boutons = tk.Frame(panneau_connexion, bg=couleur_carte)
    cadre_boutons.pack(fill=tk.X)
    tk.Button(
        cadre_boutons,
        text="Se connecter",
        command=se_connecter,
        font=("Segoe UI", 10, "bold"),
        fg="white",
        bg="#16a34a",
        activeforeground="white",
        activebackground="#15803d",
        relief=tk.FLAT,
        bd=0,
        padx=14,
        pady=10,
        cursor="hand2"
    ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))
    tk.Button(
        cadre_boutons,
        text="Passer",
        command=lambda: menu(),
        font=("Segoe UI", 10, "bold"),
        fg="white",
        bg="#334155",
        activeforeground="white",
        activebackground="#475569",
        relief=tk.FLAT,
        bd=0,
        padx=14,
        pady=10,
        cursor="hand2"
    ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(6, 0))

    fenetre.bind("<Return>", lambda event: se_connecter())
    champ_pseudo.focus_set()

    fenetre.mainloop()

