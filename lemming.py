from case import teleport, finish, piege, d_close, d_open, wall, fan


l_red = "\033[31m☻\033[0m"
l_green = "\033[32m☻\033[0m"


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
        self.li = ligne
        self.col = colonne
        self.j.grotte[ligne][colonne].arriveeCase(self)
        
    def teleporter (self, ligne, colonne):

        self.j.grotte[self.li][self.col].departCase()
        self.li = ligne
        self.col = colonne
        
        self.j.grotte[ligne][colonne].arriveeCase(self)
    
    def use_fan(self):
        """
        Propulse le lemming vers la première ouverture latérale en montant.
        """
        if self.j.grotte[self.li][self.col].contenu() != fan[0]:
            return False

        ligneDepart = self.li
        ligneDestination = self.li
        while ligneDestination > 0:
            ligneSuivante = ligneDestination - 1
            if not self.j.grotte[ligneSuivante][self.col].libre():
                break

            ligneDestination = ligneSuivante
            colonneDestination = self.col + self.dir
            if (
                0 <= colonneDestination < len(self.j.grotte[ligneDestination])
                and self.j.grotte[ligneDestination][colonneDestination].libre()
            ):
                self.deplacement(ligneDestination, colonneDestination)
                if self.j.grotte[self.li][self.col].contenu() == piege[0]:
                    self.sort()
                return True

        if ligneDestination != ligneDepart:
            self.deplacement(ligneDestination, self.col)
            if self.j.grotte[self.li][self.col].contenu() == piege[0]:
                self.sort()

        return True




    def gravite(self, colonne):
        ligneDestination = self.li
        while self.j.grotte[ligneDestination +1][colonne].libre():
            ligneDestination = ligneDestination+1
                        
        return ligneDestination

    def action(self):
        """
        Regarde si la case à coté est libre, puis si le lemming tombe sinon
        il se retourne.
        """
        
        if self.competence != "bl" or not self.j.bl_actif: # CAPACITE BLOQUEUR
            

            if (self.competence == "gp" and self.j.gp_actif and not self.j.grotte[self.li][self.col + self.dir].libre()): # CAPACITE GRIMPEUR
                if self.li > 0:
                    case_au_dessus = self.j.grotte[self.li - 1]
                    if case_au_dessus[self.col].libre():
                        self.deplacement(self.li - 1, self.col)
                        return

                    colonne_devant = self.col + self.dir
                    if (0 <= colonne_devant < len(case_au_dessus) and case_au_dessus[colonne_devant].libre()):
                        self.deplacement(self.li - 1, colonne_devant)
                        return

                self.dir = -self.dir
                return
            print(self.li, self.col, self.dir)
            if self.j.grotte[self.li][self.col + self.dir].libre(): # verifie si la case est libre
                
                ligneDestination = self.li
                # print(self.j.grotte[ligneDestination][self.col + self.dir].contenu())
                
                if self.j.grotte[ligneDestination][self.col + self.dir].contenu() == teleport[0]: # EFFET TELEPORTEUR

                    for i, ligne in enumerate(self.j.grotte):
                        for j, case in enumerate(ligne):

                            if case.contenu() == teleport[0] and (i, j) != (ligneDestination, self.col + self.dir):
                                self.teleporter(i, j)
                                return
                                
                    
                
                if self.competence != "ag" or not self.j.ag_actif: # CAPACITE ANTIGRAVITE
                    
                    colonneDestination = self.col + self.dir
                    ligneDestination = self.gravite(colonneDestination)
                    self.deplacement(ligneDestination, colonneDestination)
                 

                if self.j.grotte[self.li][self.col].contenu() == piege[0]: #PIEGE 
                    self.sort()
                    return
                self.use_fan()       
            else: # mur ou lemming devant
                if self.competence != "ag" or not self.j.ag_actif: # CAPACITE ANTIGRAVITE
                    ligneDestination = self.gravite(self.col)


                    if ligneDestination != self.li:
                        self.deplacement(ligneDestination, self.col)
                        if self.j.grotte[self.li][self.col].contenu() == piege[0]:
                            self.sort()
                        return

                self.dir = -self.dir

            
    def sort(self):
        """
        Sort le lemming du jeu en l'effaçant de la liste des lemmings. 
        """
        self.j.grotte[self.li][self.col].departCase()
        self.j.lemmings.remove(self)
        
    def appliquer_competence(self, competence):
        self.competence = competence
            
            