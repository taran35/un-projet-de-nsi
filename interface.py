import random
import tkinter as tk
from tkinter import messagebox
from pathlib import Path

from case import TAILLE, TERRAINS, generateur, wall
from bdd import insert_score
dossier_images = Path(__file__).resolve().parent / "assets"

def importImages():
    """
    Importe les images pour les terrains spéciaux et les murs.
    """
    images = {}
    for terrain in TERRAINS:
        if len(terrain) > 2 and terrain[0] != wall[0]:
            chemin_image = Path(__file__).resolve().parent / terrain[2].lstrip("/\\")
            images[terrain[0]] = tk.PhotoImage(file=str(chemin_image))

    # Texture murs choisis aleatoirement 
    chemins_tiles = sorted((dossier_images / "tiles").glob("*.png"))
    images_mur = {
        chemin.stem: tk.PhotoImage(file=str(chemin))
        for chemin in chemins_tiles
    }
    if "tile0" not in images_mur:
        chemin_tile0 = dossier_images / "tiles" / "tile0.png"
        raise FileNotFoundError(f"Image de mur manquante : {chemin_tile0}")
    return images, images_mur

lem = ["☻"]

b_on = "#2f9410"
b_off = "#0e7490"

l_color = "#cbd5e1"

class InterfaceGraphique:
    """ Crée l'intreface graphique avec tkinter """
    
    def __init__(self, jeu, on_close=None, pseudo=None):

        self.jeu = jeu
        self.on_close = on_close
        self.pseudo = pseudo
        self._fin_traitee = False


        # <------------------------- SETUP FENETRE ------------------------->
        self.fenetre = tk.Toplevel()
        self.fenetre.title("Jeu Lemmings")
        self.fenetre.protocol("WM_DELETE_WINDOW", self.fermer)

        hauteur = len(jeu.grotte)
        largeur = max(len(ligne) for ligne in jeu.grotte)

        contenu = tk.Frame(self.fenetre)
        contenu.pack()

        zone_carte = tk.Frame(contenu)
        zone_carte.pack(side=tk.LEFT)

        self.canvas = tk.Canvas(
            zone_carte,
            width=largeur * TAILLE,
            height=hauteur * TAILLE,
            bg="white"
        )
        self.canvas.pack()
        self.compteur_lemmings = tk.Label(
            zone_carte,
            font=("Segoe UI", 11, "bold"),
            anchor="w",
            padx=8,
            pady=6
        )
        self.compteur_lemmings.pack(fill=tk.X)

        # <------------------------- SETUP IMAGES ------------------------->
        # Associe aux terrains spéciaux leur image
        self.images = importImages()[0]
        self.images_mur = importImages()[1]
        self.autres_tiles = [nom for nom in self.images_mur if nom != "tile0"]

        self.tiles_murs_affichees = {}

        # textures lemmings
        self.image_fond = tk.PhotoImage(file=str(dossier_images / "fond.png"))
        self.images_lemming = {
            1: tk.PhotoImage(file=str(dossier_images / "lem1.png")),
            -1: tk.PhotoImage(file=str(dossier_images / "lem2.png"))
        }

        # <------------------------- SETUP BOUTONS ------------------------->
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

        
        



        # <------------------------- BOUTONS COMPETENCES ET LEMMINGS ------------------------->

        
        self.c_button("Ajouter un lemming", self.ajouter, colonne_active)
        self.c_ligne(colonne_active) #LIGNE DE SEPARATION 

        self.bouton_ag_test = self.c_button("Lemming AG (test)", lambda: self.ajouter("ag"), colonne_active)
        self.bouton_ag = self.c_button("Activer effet AG", lambda: self.effet("ag"), colonne_active, b_off)
        self.c_ligne(colonne_active) #LIGNE DE SEPARATION 

        self.bouton_bl_test = self.c_button("Lemming BL (test)", lambda: self.ajouter("bl"), colonne_active)
        self.bouton_bl = self.c_button("Activer effet BL", lambda: self.effet("bl"), colonne_active, b_off)
        self.c_ligne(colonne_active) #LIGNE DE SEPARATION 

        colonne_active = colonnes[1]  # Suite des commandes dans la deuxième colonne

        self.bouton_gp_test = self.c_button("Lemming GP (test)", lambda: self.ajouter("gp"), colonne_active)
        self.bouton_gp = self.c_button("Activer effet GP", lambda: self.effet("gp"), colonne_active, b_off)
        self.c_ligne(colonne_active) #LIGNE DE SEPARATION 
        

        self.c_button("Tour suivant", self.tour, colonne_active, "#16a34a")
        self.c_button("Reset", self.reinitialiser, colonne_active, "#dc2626")



        # <------------------------- INITIALISATION ------------------------->
        self._actualiser_boutons_competences()
        self.affiche()





    def affiche(self):
        """Redessine toute la carte à partir de l'état actuel du jeu."""
        self.compteur_lemmings.configure(
            text=(
                f"Lemmings utilisés : {self.jeu.lemmings_crees} "
                f"| Objectif : {self.jeu.objectif} "
                f"| Lemmings sauvés : {self.jeu.lemmings_sauves}"
                f"| Nombre lemmings pour 10/10 : {self.jeu.min_lemmings}"
            )
        )
        self.canvas.delete("all")
        for i, ligne in enumerate(self.jeu.grotte):
            for j, case in enumerate(ligne):
                x1 = j * TAILLE
                y1 = i * TAILLE
                x2 = x1 + TAILLE
                y2 = y1 + TAILLE

                # La définition du terrain fournit sa couleur et son éventuelle image.
                terrain = next(
                    (terrain for terrain in TERRAINS if case.terrain == terrain[0]),
                    None
                )
                couleur = terrain[1] if terrain is not None else "white"
                
                # Le rectangle forme le fond de la case ; l'image est dessinée par-dessus.
                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=couleur,
                    outline="black"
                )
                # <------------------------- DESSIN MURS ------------------------->
                if terrain is not None and terrain[0] == wall[0]:
                    coordonnee = (i, j)
                    if coordonnee not in self.tiles_murs_affichees:
                        # tile0 a 70 % de chances ; les autres textures se partagent 30 %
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
                # <------------------------- DESSIN TERRAIN SPECIAUX ------------------------->
                elif terrain is not None and terrain[0] in self.images:
                    self.canvas.create_image(
                        x1 + TAILLE // 2,
                        y1 + TAILLE // 2,
                        image=self.images[terrain[0]]
                    )
                elif terrain is not None and terrain[0] == generateur[0]:
                    self.canvas.create_text(
                        x1 + TAILLE // 2,
                        y1 + TAILLE // 2,
                        text=generateur[0],
                        fill="#0f172a",
                        font=("Segoe UI", 14, "bold")
                    )
                # <------------------------- DESSIN FOND ------------------------->
                elif terrain is None:
                    self.canvas.create_image(
                        x1 + TAILLE // 2,
                        y1 + TAILLE // 2,
                        image=self.image_fond
                    )
                
                # <------------------------- DESSIN LEMMINGS ------------------------->
                if case.lem is not None:
                    self.canvas.create_image(
                        x1 + TAILLE // 2,
                        y1 + TAILLE // 2,
                        image=self.images_lemming[case.lem.dir]
                    )

##########################################################
################ BOUTONS ET LIGNES #######################
##########################################################

    def c_button(self, btext, bcommand, colonne_active, accent="#8e9189"):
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

    def c_ligne(self, colonne_active):
        """ Crée une ligne de séparation entre les boutons """
        tk.Frame(colonne_active, height=1, bg= l_color).pack(fill=tk.X, pady=(10, 6))

    def _actualiser_bouton(self, bouton, texte, couleur):
        """Met à jour ensemble le texte et les couleurs d'un bouton."""
        bouton.configure(
            text=texte,
            bg=couleur,
            activebackground=couleur
        )

##########################################################
################## FONCTIONNALITÉS #######################
##########################################################

    def ajouter(self, competence=None):
        """Ajoute un lemming puis actualise les compteurs et la carte."""
        self.jeu.ajoute_lemming(competence)
        self._actualiser_boutons_competences()
        self.affiche()
        self._verifier_fin_niveau()

    def reinitialiser(self):
        """Recharge le niveau et remet aussi l'interface à son état initial."""
        self.jeu.reinitialiser()
        self._fin_traitee = False
        self.tiles_murs_affichees.clear()
        self._actualiser_boutons_competences()
        self._actualiser_bouton(self.bouton_ag, "Activer effet AG", b_off)
        self._actualiser_bouton(self.bouton_bl, "Activer effet BL", b_off)
        self._actualiser_bouton(self.bouton_gp, "Activer effet GP", b_off)
        self.affiche()

    def _actualiser_boutons_competences(self):
        """Affiche les réserves restantes et bloque les compétences épuisées."""
        boutons_competences = (
            ("ag", "AG", self.bouton_ag_test),
            ("bl", "BL", self.bouton_bl_test),
            ("gp", "GP", self.bouton_gp_test),
        )
        for competence, nom, bouton in boutons_competences:
            restant = self.jeu.competences_restantes[competence]
            bouton.configure(
                text=f"Lemming {nom} (test) : {restant}",
                state=tk.NORMAL if restant > 0 else tk.DISABLED
            )
        
    def effet(self, competence):
        """Active ou désactive l'effet global d'une compétence."""
        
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



            

    def tour(self):
        """Avance le jeu d'un tour puis redessine la carte."""
        self.jeu.tour()
        self._verifier_fin_niveau()
        self.affiche()

    def _verifier_fin_niveau(self):
        if self.jeu.score is None or self._fin_traitee:
            return

        self._fin_traitee = True
        if self.pseudo is None:
            messagebox.showinfo(
                "Niveau terminé",
                f"Niveau réussi : {self.jeu.score}/10. Connectez-vous pour enregistrer votre score."
            )
            return

        nouveau_record = insert_score(
            self.pseudo,
            self.jeu.map_id,
            self.jeu.score
        )
        message = (
            f"Nouveau meilleur score : {self.jeu.score}/10."
            if nouveau_record
            else f"Niveau réussi : {self.jeu.score}/10. Votre meilleur score n'est pas dépassé."
        )
        messagebox.showinfo("Niveau terminé", message)

    def fermer(self):
        """Ferme la fenêtre et appelle la fonction de rappel si elle est définie."""
        self.fenetre.destroy()
        if self.on_close is not None:
            self.on_close()