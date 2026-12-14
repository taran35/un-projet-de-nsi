from PIL import Image

# 1. Paramètres des chemins et de la taille
chemin_source = "assets/fond.png"  # Chemin vers ton image 23x23
chemin_destination = "assets/fond_40x40.png"
TAILLE = 40

# 2. Ouverture et redimensionnement (de 23x23 vers 40x40)
img_originale = Image.open(chemin_source)
img_redimensionnee = img_originale.resize((TAILLE, TAILLE), Image.Resampling.NEAREST)

# 3. Création du nouveau fichier image
img_redimensionnee.save(chemin_destination)


#https://kenney.nl/assets/pico-8-platformer