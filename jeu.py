import json
from pathlib import Path

from case import Case, d_close, d_open
from lemming import Lemming


class Jeu:
    """
    Objet jeu
    2 attributs :
    Une grotte qui est une matrice de cases chargée depuis un fichier JSON
    une liste des lemmings en jeu
    méthodes :
    affiche : affiche l'ensemble de la carte et les lemmings
    tour : déplace tous les lemmings une fois et lance affiche
    demarre : boucle infinie scurttant les actions au clavier
    """
    def __init__ (self, nom_de_carte):
        self.chemin_json = Path(nom_de_carte).resolve()
        self._charger_niveau()

    def _charger_niveau(self):
        with open(self.chemin_json, "r", encoding="utf-8") as fichier:
            donnees = json.load(fichier)

        chemin_map = self.chemin_json.parent / donnees["map"]
        with open(chemin_map, "r", encoding="utf-8") as fichier:
            lignes_carte = fichier.read().splitlines()

        self.grotte = [
            [Case(x, y, char) for x, char in enumerate(ligne)]
            for y, ligne in enumerate(lignes_carte)
        ]

        # <------------------------- SETUP VARIABLES ------------------------->
        self.competences_restantes = donnees["val"].copy()
        self.lemmings = []
        self.ag_actif = False
        self.bl_actif = False
        self.gp_actif = False
        self.map_id = donnees["id"]
        self.objectif = donnees["objectif"]
        self.min_lemmings = donnees["min"]
        if self.objectif < 1 or self.min_lemmings < 1:
            raise ValueError("L'objectif et le minimum de lemmings doivent être positifs.")
        self.lemmings_crees = 0
        self.lemmings_sauves = 0
        self.score = None

    def reinitialiser(self):
        """
        Réinitialise le jeu.
        """
        self._charger_niveau()
        
    def __repr__ (self):
        """"
        Retourne une représentation textuelle du jeu.
        """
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
        for lem in self.lemmings[:]:
            lem.action()
            
        # OUVERTE / FERMETURE PORTE A CHAQUE TOUR
        for ligne in self.grotte:
            for c in ligne:
                if c.terrain == d_close[0]:
                    c.__setTerrain__(d_open[0])
                elif c.terrain == d_open[0]:
                    c.__setTerrain__(d_close[0])
                
                
        
    def ajoute_lemming(self, competence=None):
        """
        Ajoute un lemming à la partie. 
        Avec une compétence si elle est disponible, sinon None.
        Retourne True si le lemming a été ajouté, False sinon.
        """
        if competence is not None and self.competences_restantes[competence] <= 0: # PLUS DE COMPETENCE DISPONIBLE
            return False

        if self.grotte[0][0].libre():
            lem = Lemming(self, 0, 0)
            lem.appliquer_competence(competence)
            self.lemmings.append(lem)
            self.lemmings_crees += 1
            self.grotte[0][0].arriveeCase(lem)
            if competence is not None: 
                self.competences_restantes[competence] -= 1
            return True
        return False

    def lemming_sauve(self):
        self.lemmings_sauves += 1
        if self.score is None and self.lemmings_sauves >= self.objectif:
            self.score = min(
                10,
                round(10 * self.min_lemmings / self.lemmings_crees)
            )
        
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
        
        
        