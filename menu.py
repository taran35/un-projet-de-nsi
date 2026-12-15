import tkinter as tk
from PIL import Image, ImageTk
from jeu import Jeu
from interface import InterfaceGraphique
from pathlib import Path

class Menu:
    """Crée l'interface graphique avec tkinter"""

    def __init__(self):


        self.fenetre = tk.Tk()
        self.fenetre.title("Menu")
        self.fenetre.state("zoomed")
        self.fenetre.geometry("600x400")

        def bouton_jouer():
            self.interface = InterfaceGraphique(
                Jeu("maps/grotte_2.json"),
                on_close=self.fenetre.deiconify
            )
            self.fenetre.withdraw()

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
        
        
        
        chemin_fond = Path(__file__).resolve().parent / "assets" / "menu_bg.png"
        self.image_fond_source = Image.open(chemin_fond)

        self.canvas = tk.Canvas(
            self.fenetre,
            bd=0,
            highlightthickness=0
        )
        self.canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self.fenetre.tk.call("lower", str(self.canvas))

        self.image_fond_item = self.canvas.create_image(0, 0, anchor=tk.NW)
        self.titre_item = self.canvas.create_text(
            0,
            0,
            text="Jeu Lemmings",
            font=("Arial Black", 50),
            fill="white"
        )
        self.canvas.bind("<Configure>", self.redimensionner_fond)
        
        menu_button("Jouer",bouton_jouer,"Cachet Std Bold",28,"#3a2edb",200,50,0.5,0.6)


    def redimensionner_fond(self, event):
        """Redimensionne l'image de fond lorsque la fenêtre est redimensionnée."""
        if event.width > 1 and event.height > 1:
            image = self.image_fond_source.resize(
                (event.width, event.height),
                Image.Resampling.LANCZOS
            )
            self.image_fond = ImageTk.PhotoImage(image)
            self.canvas.itemconfigure(self.image_fond_item, image=self.image_fond)
            self.canvas.coords(
                self.titre_item,
                event.width * 0.5,
                event.height * 0.4
            )