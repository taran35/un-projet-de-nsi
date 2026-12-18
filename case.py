
TAILLE = 40

d_close = ["Ξ","brown"]
d_open = ["Π","lightblue"]
wall = ["#","gray30","/assets/tile_40x40.png"]
finish = ["O","gold", "/assets/finish.png"]
teleport =["↔","#ffccaa","/assets/portail.png"] #yellow
generateur = ["G", "darkorange", "/assets/generateur.png"]
fan = ["F", "green"]

piege = ["~","red","/assets/piege.png"]
TERRAINS = [d_close, d_open, wall, finish, teleport, piege, generateur, fan]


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

    def has_lemming(self):
        return self.lem is not None
    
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
            lemming.j.lemming_sauve()
            lemming.sort()
        else:
            self.lem = lemming
        