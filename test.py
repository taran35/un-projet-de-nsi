from PIL import Image

image = Image.open("assets/download.jpg").convert("RGB")
image = image.resize((40, 40), Image.Resampling.NEAREST)
image.save("assets/download_40x40.jpg")


#https://kenney.nl/assets/pico-8-platformer