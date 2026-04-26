import pyttsx3

engine = pyttsx3.init('sapi5')
engine.setProperty('rate', 150)
engine.say('Hola soy Unidad Cero')
engine.runAndWait()