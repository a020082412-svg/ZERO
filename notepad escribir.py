import pyautogui
import time

print("Moviendo en 3 segundos...")
time.sleep(3)
pyautogui.moveTo(500, 500, duration=2)
print("Listo")