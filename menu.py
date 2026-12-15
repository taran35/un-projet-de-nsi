import tkinter as tk

from jeu import Jeu
from interface import InterfaceGraphique
from pathlib import Path

class Menu:
    """Crée l'interface graphique avec tkinter"""

    def __init__(self, jeu):

        self.menu = jeu

        self.fenetre = tk.Tk()
        self.fenetre.title("Menu")
        self.fenetre.state("zoomed")
        self.fenetre.geometry("600x400")

        def bouton_jouer():
            interface = InterfaceGraphique(jeu)

        # Bouton centré
        def menu_button(btext, bcommand, bfont, btaille, bbg, padx, pady, relx, rely, accent="#8e9189"):
            button = tk.Button(
                self.fenetre,
                text=btext,
                command=bcommand,
                font=(bfont, btaille),
                fg="white",
                bg=bbg,
                activeforeground="white",
                activebackground="#74776f",
                relief=tk.FLAT,
                bd=0,
                padx=padx,
                pady=pady,
                cursor="hand2",
                highlightthickness=0
            )

            button.place(relx=relx, rely=rely, anchor=tk.CENTER)
            
        menu_button("Jouer",bouton_jouer,"Cachet Std Bold",28,"#3a2edb",200,50,0.5,0.6)
        
        def menu_label(ltext, lfont, ltaille, padx, pady, relx, rely):
            label = tk.Label(
                    self.fenetre,
                    text=ltext,
                    font=(lfont, ltaille),
                    fg="white",
                    relief=tk.FLAT,
                    bd=0,
                    padx=padx,
                    pady=pady,
                    highlightthickness=0
                )
            label.place(relx=relx, rely=rely, anchor=tk.CENTER)
        
        
        
        dossier_images = Path(__file__).resolve().parent / "assets"
        bg_image = tk.PhotoImage(file=str(dossier_images / "menu_bg.png"))

        dossier_images = Path(__file__).resolve().parent / "assets"

        self.bg_image = tk.PhotoImage(
            file=str(dossier_images / "menu_bg.png")
        )

        self.canvas = tk.Canvas(
            self.fenetre,
            width=600,
            height=400,
            bd=0,
            highlightthickness=0,
            relief=tk.FLAT
        )

        self.canvas.place(relx=0, rely=0, anchor=tk.CENTER)

        self.canvas.create_image(
            0,
            0,
            image=self.bg_image,
            anchor=tk.NW
        )
        
        menu_label("Jeu Lemmings", "Arial Black", 50, 200, 50, 0.5, 0.4)
        menu_button("Jouer",bouton_jouer,"Cachet Std Bold",28,"#3a2edb",200,50,0.5,0.6)