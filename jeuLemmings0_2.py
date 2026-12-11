# Programme de jeu de Lemmings en programmation orientée objet.
# Auteur : Claude CHEVALIER-GALLAIS
# Date : 27/09/2020

TAILLE = 40

d_close = ["Ξ","brown"]
d_open = ["Π","lightblue"]
wall = ["#","gray30"]
finish = ["O","gold"]
teleport =["t","yellow"] #↔

TERRAINS = [d_close, d_open, wall, finish, teleport]

ag = -1

# CAPACITE
# "ag" -> anti gravité


lem = ["☻"]
l_red = "\033[31m☻\033[0m" #permet de mettre le personnage en rouge
l_green = "\033[32m☻\033[0m" #permet de mettre le personnage en vert

class Case:
    """
    Objet définissant une Case de la grille.
    2 attributs :
    terrain, qui représente la nature du terrain : "#" : mur, " " libre
    et "O" sortie.
    lem contient le lemming présent dans cette case.
    Méthodes : outre le constructeur et  l'afficheur, on définit une méthode
    libre qui retourne si la case est libre, et les méthodes departCase et arriveCase
    qui definit les actions à réaliser pour qu'un lemming quitte une case ou y arrive
    
        
    """
    def __init__(self, y, x, caractere=" "):
        """
        Constructeur
        """
        self.terrain = caractere
        self.x = x
        self.y = y
        self.lem = None
        
    def __str__(self):
        """
        Affiche le terrain ou le lemming avec sa direction
        """
        if self.lem == None:
            return self.terrain
        else:
            return str(self.lem)
        
    def __setTerrain__(self, val):
        self.terrain = val
    
    def libre(self):
        """
        Retourne True si la case peut contenir un nouveau lemming
        (ni un mur, ni déjà occupée)
        """
        if self.terrain in [wall[0],d_close[0]] or self.lem != None:
            return False
        else:
            return True
        
    def contenu(self):
        return self.terrain
    def coord(self):
        return [self.y, self.x]

    
    def departCase(self):
        """
        Faire quitter la case à un lemming
        """
        self.lem = None
        
    def arriveeCase(self,lemming):
        """
        Etudie la case d'arrivée. Si c'est 0 on détruit le lemming,
        sinon, on le met sur la case d'arrivée. 
        """
        if self.terrain == finish[0]:
            lemming.sort()
        else:
            self.lem = lemming
        
        

class Lemming:
    """
    Objet lemming : 4 attributs :
    j : attache le lemming à la classe jeu en cours
    li, col: indique la ligne et la colonne où se trouve le lemming
    dir : indique la direction du lemming
    Méthodes : constructeur et afficheur
    déplacement indiqe si le lemming peut se déplacer dans la case (ligne, colonne)
    et le fait
    action : regarde si le lemming peut avancer et tomber, avancer, ou se retourner
    sort : sortir du jeu
    
    """
    def __init__(self, jeu, ligne, colonne):
        """
        Constructeur
        """
        self.j = jeu
        self.li = ligne
        self.col = colonne
        self.dir = 1
        self.competence = None
        
    def __str__(self):
        """
        Affiche le lemming
        """
        if self.dir == 1:
            return l_red
        else:
            return l_green
        
    def __repr__(self):
        return str(( self.li, self.col, self.dir))
        
    def deplacement (self, ligne, colonne):
        """
        deplace le lemming sur la case (ligne, colonne).
        
        """
        self.j.grotte[self.li][self.col].departCase()
        self.j.grotte[ligne][colonne].arriveeCase(self)
        
        #self.li=ligne
        #self.col = colonne
    def teleporter (self, ligne, colonne):

        self.j.grotte[self.li][self.col].departCase()
        self.li = ligne
        self.col = colonne
        
        self.j.grotte[ligne][colonne].arriveeCase(self)
    
    def action(self):
        """
        Regarde si la case à coté est libre, puis si le lemming tombe sinon
        il se retourne.
        """
        
        
            
        if self.j.grotte[self.li][self.col + self.dir].libre():
            
            ligneDestination = self.li
            # print(self.j.grotte[ligneDestination][self.col + self.dir].contenu())
            
            if self.j.grotte[ligneDestination][self.col + self.dir].contenu() == teleport[0]:

                for i, ligne in enumerate(self.j.grotte):
                    for j, case in enumerate(ligne):

                        if case.contenu() == teleport[0] and (i, j) != (ligneDestination, self.col + self.dir):
                            self.teleporter(i, j)
                            return
                            
                
            
            if self.competence != "ag" or not self.j.ag_actif: # CAPACITE ANTIGRAVITE
                
                while self.j.grotte[ligneDestination +1][self.col + self.dir].libre():
                    ligneDestination = ligneDestination+1
                    
            self.deplacement(ligneDestination, self.col+ self.dir)
            self.li = ligneDestination
            self.col = self.col + self.dir           
        else:
            self.dir= -self.dir
            
    def sort(self):
        """
        Sort le lemming du jeu en l'effaçant de la liste des lemmings. 
        """
        self.j.lemmings.remove(self)
        
    def appliquer_competence(self, competence):
        self.competence = competence
            
            
class Jeu:
    """
    Objet jeu
    2 attributs :
    Une grotte qui est une matrice de cases chargée par lecture d'un fichier texte
    une liste des lemmings en jeu
    méthodes :
    affiche : affiche l'ensemble de la carte et les lemmings
    tour : déplace tous les lemmings une fois et lance affiche
    demarre : boucle infinie scurttant les actions au clavier
    """
    def __init__ (self, nom_de_carte):
        carte = open(nom_de_carte, "r", encoding="utf-8")
        self.grotte = [[Case( x, y, char) for x, char in enumerate(ligne) if char != "\n"] for y, ligne in enumerate(carte.readlines())]
        carte.close

        self.lemmings = []
        self.ag_actif = False
        
    def __repr__ (self):
        return str(self.lemmings)
    
    def affiche(self):
        """
        Affiche la grille complète.
        
        """
        for ligne in self.grotte:
            for case in ligne:
                print(case, end= '')
            print()
        print('\n')
        
    def tour(self):
        """
        Fait agir chaque lemming un par un
        """
        for lem in self.lemmings:
            lem.action()
            
        # OUVERTE / FERMETURE PORTE A CHAQUE TOUR
        for ligne in self.grotte:
            for c in ligne:
                if c.terrain == d_close[0]:
                    c.__setTerrain__(d_open[0])
                elif c.terrain == d_open[0]:
                    c.__setTerrain__(d_close[0])
                
                
        
    def ajoute_lemming(self, competence=None):
        if self.grotte[0][0].libre():
            lem = Lemming(self, 0, 0)
            lem.appliquer_competence(competence)
            self.lemmings.append(lem)
            self.grotte[0][0].arriveeCase(lem)
        
    def demarre(self):
        """
        Permet les commandes de l'utilisateur
        Boucle infinie
        """

        cmd =" "
        while cmd !="q":
            
            if cmd == "l":
                self.ajoute_lemming()
            else:
                self.tour()
            self.affiche()
            cmd = input("Entrez q pour quitter, l pour créer un lemming et une autre touche pour executer un tour ")
        
        
        
        
        

import tkinter as tk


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
        global ag
        if competence == "ag":
            self.jeu.ag_actif = not self.jeu.ag_actif
            

    def tour(self):

        self.jeu.tour()
        self.affiche()

        
jeu=Jeu("grotte_1_test.txt")
#jeu.demarre()                
interface = InterfaceGraphique(jeu)
        
    

























# Pour les tests :
if __name__=="__main__":
    import doctest
    doctest.testmod()
