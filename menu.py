import tkinter as tk
from PIL import Image, ImageTk
from jeu import Jeu
from interface import InterfaceGraphique
from bdd import meilleur_score
from pathlib import Path
import json

def getMap():
    """
    Retourne les chemins des configurations et les informations de chaque carte.
    """
    dossier = Path(__file__).resolve().parent / "maps"
    maps = []
    for fichier in dossier.glob("*.json"): 
        try:
            with fichier.open("r", encoding="utf-8") as f:
                donnees = json.load(f)
            maps.append((fichier, donnees))
        except (json.JSONDecodeError, OSError) as erreur:
            raise ValueError(f"Erreur lors de la lecture du fichier {fichier}: {erreur}")
    return maps

class Menu:
    """
    Crée l'interface graphique avec tkinter
    """

    def __init__(self, master, pseudo=None):

        self.pseudo = pseudo

        self.fenetre = tk.Toplevel(master)
        self.fenetre.title("Jeu Lemmings")
        self.fenetre.geometry("1600x800")

        
        # <------------------------- BACKGROUND IMAGE ------------------------->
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
        self.titre_item = self.canvas.create_text(0, 0, text="Jeu Lemmings", font=("Arial Black", 50), fill="white")
        self.canvas.bind("<Configure>", self.redimensionner_fond)

        # <------------------------- MAP BUTTONS ------------------------->
        self.cartes = getMap()
        self.boutons_cartes = {}
        
        def boutons_grotte():
            jouer.place_forget()
            self.canvas.delete(self.titre_item)
            for index, (chemin_json, map) in enumerate(self.cartes): # Pour chaque map
                self.boutons_cartes[map["id"]] = self.map_button(
                    map["name"],
                    chemin_json,
                    "#3a2edb",
                    0.1 + index * 0.15,
                    map["id"]
                )

        jouer = self.menu_button("jouer", 
                                boutons_grotte, 
                                "Cachet Std Bold", 
                                28, 
                                "#3a2edb", 
                                200, 
                                50, 
                                0.5, 
                                0.6
                                )
        

    def map_button(self, nom, chemin_json, color, rely, map_id):
        """"
        Crée un bouton pour la carte avec le nom et le chemin du fichier JSON.
        """
        score = meilleur_score(self.pseudo, map_id) if self.pseudo is not None else None
        if score is not None:
            nom = f"{nom} ({score}/10)"
            color = "#0ec25f"
        return self.menu_button(
            nom,
            lambda: self.bouton_jouer(chemin_json),
            "Cachet Std Bold",
            20,
            color,
            100,
            25,
            0.5,
            rely
        )

    def menu_button(self, btext, bcommand, bfont, btaille, bbg, padx, pady, relx, rely, accent="#8e9189"):
        """
        Crée un bouton avec les paramètres spécifiés.
        """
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
        return button

    def menu_label(self, ltext, lfont, ltaille, padx, pady, relx, rely):
        """
        crée un label avec les paramètres spécifiés.
        """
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
        

    def bouton_jouer(self, chemin_json):
        """
        Lance le jeu avec la carte spécifiée.
        """
        self.interface = InterfaceGraphique(
            Jeu(chemin_json),
            on_close=self.retour_menu,
            pseudo=self.pseudo
        )
        self.fenetre.withdraw()

    def actualiser_scores(self):
        if self.pseudo is None:
            return

        for _, carte in self.cartes:
            score = meilleur_score(self.pseudo, carte["id"])
            nom = carte["name"]
            if score is not None:
                nom = f"{nom} ({score}/10)"
            self.boutons_cartes[carte["id"]].configure(text=nom)

    def retour_menu(self):
        self.actualiser_scores()
        self.fenetre.deiconify()


    def redimensionner_fond(self, event):
        """
        Redimensionne l'image de fond lorsque la fenêtre est redimensionnée.
        """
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