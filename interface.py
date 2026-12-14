import random
import tkinter as tk
from pathlib import Path

from case import TAILLE, TERRAINS, d_close, d_open, teleport, wall
from jeu import Jeu


lem = ["☻"]

b_on = "#2f9410"
b_off = "#0e7490"

l_color = "#cbd5e1"

class InterfaceGraphique:
    """ Crée l'intreface graphique avec tkinter """
    
    def __init__(self, jeu):

        self.jeu = jeu

        self.fenetre = tk.Tk()
        self.fenetre.title("Jeu Lemmings")

        hauteur = len(jeu.grotte)
        largeur = max(len(ligne) for ligne in jeu.grotte)

        self.canvas = tk.Canvas(
            self.fenetre,
            width=largeur * TAILLE,
            height=hauteur * TAILLE,
            bg="white"
        )
        
        contenu = tk.Frame(self.fenetre)
        contenu.pack()

        self.canvas = tk.Canvas(
            contenu,
            width=largeur * TAILLE,
            height=hauteur * TAILLE,
            bg="white"
        )
        self.canvas.pack(side=tk.LEFT)

        # <------------------------- IMPORT IMAGES ------------------------->
        self.images = {}
        for terrain in TERRAINS:
            if len(terrain) > 2 and terrain[0] != wall[0]:
                chemin_image = Path(__file__).resolve().parent / terrain[2].lstrip("/\\")
                self.images[terrain[0]] = tk.PhotoImage(file=str(chemin_image))

        dossier_images = Path(__file__).resolve().parent / "assets"
        chemins_tiles = sorted((dossier_images / "tiles").glob("*.png"))
        self.images_mur = {
            chemin.stem: tk.PhotoImage(file=str(chemin))
            for chemin in chemins_tiles
        }
        if "tile0" not in self.images_mur:
            chemin_tile0 = dossier_images / "tiles" / "tile0.png"
            raise FileNotFoundError(f"Image de mur manquante : {chemin_tile0}")
        self.autres_tiles = [nom for nom in self.images_mur if nom != "tile0"]
        self.tiles_murs_affichees = {}

        self.image_fond = tk.PhotoImage(file=str(dossier_images / "fond.png"))
        self.images_lemming = {
            1: tk.PhotoImage(file=str(dossier_images / "lem1.png")),
            -1: tk.PhotoImage(file=str(dossier_images / "lem2.png"))
        }

        # <------------------------- BOUTONS ------------------------->
        boutons = tk.Frame(
            contenu,
            width=230,
            padx=12,
            pady=12,
            bg="#eef2f7"
        )
        boutons.pack(side=tk.RIGHT, fill=tk.Y)
        boutons.pack_propagate(False)

        boutons.configure(width=460)

        colonnes = [tk.Frame(boutons, bg="#eef2f7") for _ in range(2)]
        for colonne in colonnes:
            colonne.pack(side=tk.LEFT, fill=tk.Y, padx=4)

        colonne_active = colonnes[0]

        tk.Label(
            boutons,
            text="COMMANDES",
            font=("Segoe UI", 11, "bold"),
            fg="#4b5563",
            bg="#eef2f7"
        ).pack(fill=tk.X, pady=(0, 12))

        def c_ligne():
            """ Crée une ligne de séparation entre les boutons """
            tk.Frame(colonne_active, height=1, bg= l_color).pack(fill=tk.X, pady=(10, 6))



        def c_button(btext, bcommand, accent="#8e9189"):
            """ Crée un bouton avec le texte, la commande et la couleur donnée """
            button = tk.Button(
                colonne_active,
                text=btext, 
                command=bcommand,
                font=("Segoe UI", 10),
                fg="white",
                bg=accent,
                activeforeground="white",
                activebackground=accent,
                relief=tk.FLAT,
                bd=0,
                padx=12,
                pady=9,
                cursor="hand2",
                highlightthickness=0
            )
            button.pack(fill=tk.X, pady=4)
            return button

        
        c_button("Ajouter un lemming", self.ajouter)
        c_ligne() #LIGNE DE SEPARATION 

        c_button("Lemming AG (test)", lambda: self.ajouter("ag"))
        self.bouton_ag = c_button("Activer effet AG", lambda: self.effet("ag"), b_off)
        c_ligne() #LIGNE DE SEPARATION 

        c_button("Lemming BL (test)", lambda: self.ajouter("bl"))
        self.bouton_bl = c_button("Activer effet BL", lambda: self.effet("bl"), b_off)
        c_ligne() #LIGNE DE SEPARATION 

        colonne_active = colonnes[1] # 2eme colonne de boutons

        c_button("Lemming GP (test)", lambda: self.ajouter("gp"))
        self.bouton_gp = c_button("Activer effet GP", lambda: self.effet("gp"), b_off)
        c_ligne() #LIGNE DE SEPARATION 
        

        c_button("Tour suivant", self.tour, "#16a34a")


        self.affiche()
        self.fenetre.mainloop()




    def affiche(self):
        self.canvas.delete("all")
        for i, ligne in enumerate(self.jeu.grotte):
            for j, case in enumerate(ligne):
                x1 = j * TAILLE
                y1 = i * TAILLE
                x2 = x1 + TAILLE
                y2 = y1 + TAILLE

                terrain = next(
                    (terrain for terrain in TERRAINS if case.terrain == terrain[0]),
                    None
                )
                couleur = terrain[1] if terrain is not None else "white"
                
                # <------------------------- TERRAIN ------------------------->
                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=couleur,
                    outline="black"
                )

                # <------------------------- OBJETS SPECIAUX ------------------------->

                if terrain is not None and terrain[0] == wall[0]:
                    coordonnee = (i, j)
                    if coordonnee not in self.tiles_murs_affichees:
                        if self.autres_tiles and random.random() >= 0.7:
                            nom_tile = random.choice(self.autres_tiles)
                        else:
                            nom_tile = "tile0"
                        self.tiles_murs_affichees[coordonnee] = nom_tile
                    self.canvas.create_image(
                        x1 + TAILLE // 2,
                        y1 + TAILLE // 2,
                        image=self.images_mur[self.tiles_murs_affichees[coordonnee]]
                    )
                elif terrain is not None and terrain[0] in self.images:
                    self.canvas.create_image(
                        x1 + TAILLE // 2,
                        y1 + TAILLE // 2,
                        image=self.images[terrain[0]]
                    )
                elif terrain is None:
                    self.canvas.create_image(
                        x1 + TAILLE // 2,
                        y1 + TAILLE // 2,
                        image=self.image_fond
                    )
                
                
#                case.terrain[0] != "#":
#                    self.canvas.create_text(
#                        x1 + TAILLE // 2,
#                        y1 + TAILLE // 2,
#                        text= case.terrain[0],
#                        font=("Arial", 24)
#                    )
#                 
#                 if case.terrain == d_close[0]:
#                     self.canvas.create_text(
#                         x1 + TAILLE // 2,
#                         y1 + TAILLE // 2,
#                         text= d_close[0],
#                         font=("Arial", 24)
#                     )
# 
#                 elif case.terrain == d_open[0]:
#                     self.canvas.create_text(
#                         x1 + TAILLE // 2,
#                         y1 + TAILLE // 2,
#                         text= d_open[0],
#                         font=("Arial", 24)
#                     )
#                     
#                 elif case.terrain == teleport[0]:
#                     self.canvas.create_text(
#                         x1 + TAILLE // 2,
#                         y1 + TAILLE // 2,
#                         text= teleport[0],
#                         font=("Arial", 24)
#                     )
#                     
                # <------------------------- LEMMINGS ------------------------->
                if case.lem is not None:
                    self.canvas.create_image(
                        x1 + TAILLE // 2,
                        y1 + TAILLE // 2,
                        image=self.images_lemming[case.lem.dir]
                    )

                    
                    
    def ajouter(self, competence=None):
        """ Ajouter un lemming sur la map (avec / sans competence)"""
        self.jeu.ajoute_lemming(competence)
        self.affiche()
        
    def effet(self, competence):
        """ activer / desactiver un effet donné"""
        
        if competence == "ag":
            self.jeu.ag_actif = not self.jeu.ag_actif
            self._actualiser_bouton(
                self.bouton_ag,
                "Désactiver effet AG" if self.jeu.ag_actif else "Activer effet AG",
                b_on if self.jeu.ag_actif else b_off
            )
        elif competence == "bl":
            self.jeu.bl_actif = not self.jeu.bl_actif
            self._actualiser_bouton(
                self.bouton_bl,
                "Désactiver effet BL" if self.jeu.bl_actif else "Activer effet BL",
                b_on if self.jeu.bl_actif else b_off
            )
        elif competence == "gp":
                    self.jeu.gp_actif = not self.jeu.gp_actif
                    self._actualiser_bouton(
                        self.bouton_gp,
                        "Désactiver effet GP" if self.jeu.gp_actif else "Activer effet GP",
                        b_on if self.jeu.gp_actif else b_off
                    )


    def _actualiser_bouton(self, bouton, texte, couleur):
        bouton.configure(
            text=texte,
            bg=couleur,
            activebackground=couleur
        )
            

    def tour(self):

        self.jeu.tour()
        self.affiche()

        