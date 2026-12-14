from case import Case, d_close, d_open
from lemming import Lemming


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
        self.bl_actif = False
        self.gp_actif = False
        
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
        
        
        