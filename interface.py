import tkinter as tk

from case import TAILLE, TERRAINS, d_close, d_open, teleport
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

        tk.Label(
            boutons,
            text="COMMANDES",
            font=("Segoe UI", 11, "bold"),
            fg="#4b5563",
            bg="#eef2f7"
        ).pack(fill=tk.X, pady=(0, 12))

        def c_ligne():
            """ Crée une ligne de séparation entre les boutons """
            tk.Frame(boutons, height=1, bg= l_color).pack(fill=tk.X, pady=(10, 6))



        def c_button(btext, bcommand, accent="#8e9189"):
            """ Crée un bouton avec le texte, la commande et la couleur donnée """
            button = tk.Button(
                boutons,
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

                # <------------------------- COULEURS ------------------------->
                couleur = "white"
                for terrain in TERRAINS:
                    if case.terrain == terrain[0]:
                        couleur = terrain[1]
                        break
                
                # <------------------------- TERRAIN ------------------------->
                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=couleur,
                    outline="black"
                )

                # <------------------------- OBJETS SPECIAUX ------------------------->
                if case.terrain[0] != "#":
                    self.canvas.create_text(
                        x1 + TAILLE // 2,
                        y1 + TAILLE // 2,
                        text= case.terrain[0],
                        font=("Arial", 24)
                    )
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
                    couleur = "red" if case.lem.dir == 1 else "green"
                    self.canvas.create_text(
                        x1 + TAILLE // 2,
                        y1 + TAILLE // 2,
                        text= lem[0],
                        fill=couleur,
                        font=("Arial", 24)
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


    def _actualiser_bouton(self, bouton, texte, couleur):
        bouton.configure(
            text=texte,
            bg=couleur,
            activebackground=couleur
        )
            

    def tour(self):

        self.jeu.tour()
        self.affiche()

        