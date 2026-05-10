from guizero import App, Text, TextBox, PushButton, Window, Picture, Slider
import pygame


app = App(title="STRANGER JUMP", width=640, height=480)
fondo = Picture(app, image="empezar.png", width=640, height=480)

button = PushButton(app, text="Haz click para empezar" )
button.bg ="black"
button.font= "Benguiat-Bold"
button.text_color = "red"
button.text_size= 15
button.tk.place(x=195, y=330)

pygame.init()
pygame.mixer.init()
pygame.mixer.music.load("videoplayback.mp3")
pygame.mixer.music.play()

app.display()