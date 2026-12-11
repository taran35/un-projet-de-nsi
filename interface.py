import tkinter as tk

from case import TAILLE, TERRAINS, d_close, d_open, teleport
from jeu import Jeu


lem = ["☻"]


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
        boutons = tk.Frame(contenu)
        boutons.pack(side=tk.RIGHT, padx=10, anchor="n")
        
        
        def c_button(btext,bcommand):
            tk.Button(
                boutons,
                text=btext,
                command=bcommand
            ).pack(side=tk.TOP)
        
        c_button("Ajouter un lemming",self.ajouter)
        c_button("lemming ag (test)",lambda:self.ajouter("ag"))
        c_button("Effet ag",lambda:self.effet("ag"))
        c_button("lemming bl (test)",lambda:self.ajouter("bl"))
        c_button("Effet bl",lambda:self.effet("bl"))
        c_button("Tour suivant",self.tour)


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
        elif competence == "bl":
            self.jeu.bl_actif = not self.jeu.bl_actif
            

    def tour(self):

        self.jeu.tour()
        self.affiche()

        