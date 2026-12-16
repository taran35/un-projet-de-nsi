from case import teleport, finish, lave, d_close, d_open, wall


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
        
        if self.competence != "bl" or not self.j.bl_actif: # CAPACITE BLOQUEUR
            if (
                self.competence == "gp"
                and self.j.gp_actif
                and not self.j.grotte[self.li][self.col + self.dir].libre()
            ): # CAPACITE GRIMPEUR
                if self.li > 0:
                    case_au_dessus = self.j.grotte[self.li - 1]
                    if case_au_dessus[self.col].libre():
                        self.deplacement(self.li - 1, self.col)
                        self.li -= 1
                        return

                    colonne_devant = self.col + self.dir
                    if (
                        0 <= colonne_devant < len(case_au_dessus)
                        and case_au_dessus[colonne_devant].libre()
                    ):
                        self.deplacement(self.li - 1, colonne_devant)
                        self.li -= 1
                        self.col = colonne_devant
                        return

                self.dir = -self.dir
                return
                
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
                    
                    while self.j.grotte[ligneDestination +1][self.col + self.dir].libre():
                        ligneDestination = ligneDestination+1
                        
                self.deplacement(ligneDestination, self.col+ self.dir)
                self.li = ligneDestination
                self.col = self.col + self.dir   

                if self.j.grotte[self.li][self.col].contenu() == lave[0]: #PIEGE LAVE
                    self.sort()
                    return
                            
            else: # mur ou lemming devant
                if self.competence != "ag" or not self.j.ag_actif: # CAPACITE ANTIGRAVITE
                    ligneDestination = self.li
                    while (
                        ligneDestination + 1 < len(self.j.grotte)
                        and self.j.grotte[ligneDestination + 1][self.col].libre()
                    ):
                        ligneDestination += 1

                    if ligneDestination != self.li:
                        self.deplacement(ligneDestination, self.col)
                        self.li = ligneDestination
                        if self.j.grotte[self.li][self.col].contenu() == lave[0]:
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
            
            