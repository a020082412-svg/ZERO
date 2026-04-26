import random
import subprocess
import re
import json
import os
import time
import sqlite3
import threading
from datetime import datetime
import pyautogui
import pyttsx3
from playwright.sync_api import sync_playwright
from zero_window import ZeroWindow
from zero_archivos import manejar_comando_archivo
from fastapi import FastAPI
from zero_core import ZeroSystem
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
zero = ZeroSystem()

# 🔥 permitir conexión con tu web
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/analizar/{item}")
def analizar(item: str):
    return zero.analizar_albion(item)
# ── Config ─────────────────────────────────────────────────────────────────

XP_FILE = "memory.json"
LOG_FILE = "unidad_cero_log.txt"
DB_FILE  = "zero_memoria.db"

xp    = 0
level = 1

skills = {
    "economia":      10,
    "redaccion":     10,
    "idiomas":       10,
    "codigo":        10,
    "investigacion": 10,
    "computer_use":  10
}

skill_tree = {
    "analisis_financiero":    False,
    "escritura_avanzada":     False,
    "multilingue":            False,
    "arquitectura_software":  False,
    "investigacion_autonoma": False
}

# ── Ventana Zero ───────────────────────────────────────────────────────────

zero_win = None

def start_window():
    global zero_win
    zero_win = ZeroWindow()
    zero_win.run()

def ui(expression=None, status=None, thought=None, speciality=None):
    if zero_win is None:
        return
    def _update():
        if expression:
            zero_win.set_expression(expression)
        if status:
            zero_win.set_status(status)
        if thought:
            zero_win.set_thought(thought)
        if speciality:
            zero_win.set_speciality(speciality)
        zero_win.update_stats(level, xp)
    zero_win.root.after(0, _update)

# ── Voz ────────────────────────────────────────────────────────────────────

engine = pyttsx3.init("sapi5")
engine.setProperty("rate", 155)

def hablar(texto):
    print(f"[ZERO] {texto}")
    ui(expression="speaking", status=texto[:60])
    try:
        engine.say(texto)
        engine.runAndWait()
    except Exception:
        pass
    ui(expression="idle", status="Pensando~")

# ── Base de datos ──────────────────────────────────────────────────────────

def init_db():
    con = sqlite3.connect(DB_FILE)
    cur = con.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS aprendizaje (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT,
            especialidad TEXT,
            tema TEXT,
            resumen TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS temas_vistos (
            tema TEXT PRIMARY KEY
        )
    """)
    con.commit()
    con.close()

def tema_ya_visto(tema):
    con = sqlite3.connect(DB_FILE)
    cur = con.cursor()
    cur.execute("SELECT 1 FROM temas_vistos WHERE tema=?", (tema,))
    result = cur.fetchone()
    con.close()
    return result is not None

def marcar_tema(tema):
    con = sqlite3.connect(DB_FILE)
    cur = con.cursor()
    cur.execute("INSERT OR IGNORE INTO temas_vistos VALUES (?)", (tema,))
    con.commit()
    con.close()

def guardar_aprendizaje(especialidad, tema, resumen):
    con = sqlite3.connect(DB_FILE)
    cur = con.cursor()
    cur.execute(
        "INSERT INTO aprendizaje (fecha, especialidad, tema, resumen) VALUES (?,?,?,?)",
        (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), especialidad, tema, resumen)
    )
    con.commit()
    con.close()
    marcar_tema(tema)

def temas_aprendidos():
    con = sqlite3.connect(DB_FILE)
    cur = con.cursor()
    cur.execute("SELECT especialidad, tema, fecha FROM aprendizaje ORDER BY id DESC LIMIT 20")
    rows = cur.fetchall()
    con.close()
    return rows

# ── Log ────────────────────────────────────────────────────────────────────

def guardar_log(texto):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"\n[{ts}] {texto}\n")

# ── Memoria XP ─────────────────────────────────────────────────────────────

def save_memory():
    with open(XP_FILE, "w", encoding="utf-8") as f:
        json.dump({"xp": xp, "level": level, "skills": skills, "skill_tree": skill_tree}, f, indent=2)

def load_memory():
    global xp, level, skills, skill_tree
    if os.path.exists(XP_FILE):
        try:
            with open(XP_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                xp         = data.get("xp", xp)
                level      = data.get("level", level)
                skills     = data.get("skills", skills)
                skill_tree = data.get("skill_tree", skill_tree)
        except Exception as e:
            print(f"Error cargando memoria: {e}")

def unlock_skills():
    if level >= 3:  skill_tree["investigacion_autonoma"] = True
    if level >= 5:  skill_tree["analisis_financiero"]    = True
    if level >= 8:  skill_tree["escritura_avanzada"]     = True
    if level >= 12: skill_tree["multilingue"]            = True
    if level >= 15: skill_tree["arquitectura_software"]  = True

# ── Llama ──────────────────────────────────────────────────────────────────

def ask_llama(prompt):
    try:
        result = subprocess.run(
            ["ollama", "run", "llama3", "Siempre responde en espanol.\n\n" + prompt],
            capture_output=True, text=True, encoding="utf-8", timeout=120
        )
        if result and result.stdout:
            return result.stdout.strip()
        return ""
    except Exception as e:
        print(f"Error Ollama: {e}")
        return ""

# ── Web ────────────────────────────────────────────────────────────────────

def buscar_en_google(query):
    ui(expression="investigating", status="Buscando en Google~", thought=query)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            page = browser.new_page()
            page.goto("https://google.com")
            page.wait_for_timeout(2000)
            page.fill('textarea[name="q"]', query)
            page.press('textarea[name="q"]', "Enter")
            page.wait_for_timeout(3000)
            resultados = page.query_selector_all("h3")
            textos = [r.inner_text() for r in resultados[:5] if r.inner_text()]
            browser.close()
        return textos
    except Exception as e:
        print(f"Error busqueda: {e}")
        return []

def investigar(tema):
    hablar("Investigando " + tema)
    resultados = buscar_en_google(tema)
    if not resultados:
        return "Sin resultados."
    resumen = ask_llama(
        "Basandote en estos titulos sobre " + tema + ":\n" +
        "\n".join(resultados) +
        "\nEscribe un resumen util en 3 oraciones."
    )
    print("\n[RESUMEN] " + resumen)
    ui(expression="happy", thought=resumen[:80])
    hablar(resumen[:150])
    guardar_log("INVESTIGACION: " + tema + "\n" + resumen)
    return resumen

# ── Temas ──────────────────────────────────────────────────────────────────

TEMAS = {
    "economia": [
        "inflacion y tipos de interes 2025",
        "mercados financieros emergentes",
        "criptomonedas y economia global",
        "PIB de Mexico 2025",
        "teoria economica keynesiana vs austriaca",
        "comercio exterior y aranceles",
        "inversion extranjera directa en Mexico",
        "bolsa de valores para principiantes",
        "finanzas personales y ahorro",
        "economia circular y sostenibilidad"
    ],
    "redaccion": [
        "tecnicas de escritura persuasiva",
        "como escribir un ensayo argumentativo",
        "redaccion de correos profesionales",
        "estructura de un articulo periodistico",
        "storytelling en comunicacion empresarial",
        "como escribir reportes ejecutivos",
        "redaccion academica estilo APA",
        "escritura creativa y narrativa"
    ],
    "idiomas": [
        "phrasal verbs en ingles mas usados",
        "diferencias entre ingles britanico y americano",
        "vocabulario de negocios en ingles",
        "falsos cognados espanol ingles",
        "gramatica avanzada en ingles",
        "expresiones idiomaticas en ingles",
        "ingles para entrevistas de trabajo",
        "pronunciacion y acento en ingles"
    ],
    "codigo": [
        "patrones de diseno en Python",
        "algoritmos de ordenamiento eficientes",
        "APIs REST con Flask Python",
        "bases de datos SQLite en Python",
        "programacion orientada a objetos Python",
        "manejo de errores y excepciones Python",
        "decoradores y funciones lambda Python",
        "async await en Python",
        "testing con pytest en Python",
        "web scraping con BeautifulSoup"
    ]
}

def elegir_tema_nuevo(especialidad):
    opciones = TEMAS[especialidad].copy()
    random.shuffle(opciones)
    for tema in opciones:
        if not tema_ya_visto(tema):
            return tema
    con = sqlite3.connect(DB_FILE)
    cur = con.cursor()
    cur.execute("DELETE FROM temas_vistos")
    con.commit()
    con.close()
    hablar("He aprendido todos los temas. Reiniciando ciclo.")
    return random.choice(opciones)

# ── Entrenamiento ──────────────────────────────────────────────────────────

def entrenar(especialidad):
    global xp
    tema = elegir_tema_nuevo(especialidad)
    ui(expression="thinking", speciality="[ " + especialidad.upper() + " ]", thought=tema)
    print("\n[" + especialidad.upper() + "] " + tema)

    if especialidad == "economia":
        hablar("Estudiando economia. Tema: " + tema)
        ui(expression="working")
        resumen = investigar(tema)
        analisis = ask_llama("Eres experto en economia. Analiza en 4 puntos clave: " + tema + "\nContexto: " + resumen)
        print("\n[ANALISIS]\n" + analisis)
        guardar_aprendizaje(especialidad, tema, analisis)
        guardar_log("ECONOMIA [" + tema + "]:\n" + analisis)
        skills["economia"] += 2
        xp_g = 120

    elif especialidad == "redaccion":
        hablar("Practicando redaccion sobre " + tema)
        ui(expression="working")
        texto = ask_llama("Eres experto en redaccion. Escribe un parrafo de alta calidad sobre: " + tema)
        print("\n[REDACCION]\n" + texto)
        guardar_aprendizaje(especialidad, tema, texto)
        guardar_log("REDACCION [" + tema + "]:\n" + texto)
        skills["redaccion"] += 2
        xp_g = 100

    elif especialidad == "idiomas":
        hablar("Leccion de ingles: " + tema)
        ui(expression="working")
        leccion = ask_llama("Eres profesor de ingles. Crea una leccion practica sobre: " + tema + "\nIncluye ejemplos en ingles y traduccion al espanol.")
        print("\n[LECCION]\n" + leccion)
        guardar_aprendizaje(especialidad, tema, leccion)
        guardar_log("IDIOMAS [" + tema + "]:\n" + leccion)
        skills["idiomas"] += 2
        xp_g = 100

    elif especialidad == "codigo":
        hablar("Entrenando codigo: " + tema)
        ui(expression="coding")
        reto = ask_llama("Genera un reto de programacion Python sobre: " + tema + ". Solo el reto.")
        solucion = ask_llama("Resuelve en Python:\n" + reto + "\nSolo el codigo.")
        print("\n[RETO]\n" + reto + "\n\n[SOLUCION]\n" + solucion)
        guardar_aprendizaje(especialidad, tema, "Reto: " + reto + "\nSolucion: " + solucion)
        guardar_log("CODIGO [" + tema + "]:\nReto: " + reto + "\nSolucion: " + solucion)
        skills["codigo"] += 2
        xp_g = 110

    else:
        xp_g = 50

    xp += xp_g
    hablar("Listo. Gane " + str(xp_g) + " puntos de experiencia.")
    ui(expression="happy", status="+" + str(xp_g) + " XP~")
    return xp_g

# ── Modo autonomo ──────────────────────────────────────────────────────────

def modo_autonomo(ciclos=20, pausa=60):
    global xp, level
    hablar("Iniciando modo autonomo. " + str(ciclos) + " ciclos de entrenamiento.")
    guardar_log("\n" + "="*50 + "\nMODO AUTONOMO - " + str(ciclos) + " ciclos\n" + "="*50)
    ui(expression="thinking", status="Modo autonomo activo~")

    especialidades = list(TEMAS.keys())

    for ciclo in range(1, ciclos + 1):
        unlock_skills()
        print("\n" + "="*40)
        print("  CICLO " + str(ciclo) + "/" + str(ciclos) + " | Lv." + str(level) + " | XP " + str(xp))
        print("="*40)
        ui(status="Ciclo " + str(ciclo) + "/" + str(ciclos), thought="Lv." + str(level) + " | XP " + str(xp))
        hablar("Ciclo " + str(ciclo) + " de " + str(ciclos))

        especialidad = random.choice(especialidades)
        entrenar(especialidad)
        skills["investigacion"] += 1

        new_level = (xp // 100) + 1
        if new_level > level:
            while level < new_level:
                level += 1
                for s in skills:
                    skills[s] += 1
                hablar("Subi al nivel " + str(level) + ". Cada vez soy mas inteligente.")
                ui(expression="levelup", status="LEVEL UP! Lv." + str(level))
                guardar_log("LEVEL UP -> " + str(level))
                time.sleep(2)

        save_memory()
        ui(expression="idle")

        if ciclo < ciclos:
            print("\nEsperando " + str(pausa) + "s...")
            ui(status="Descansando " + str(pausa) + "s~", expression="idle")
            hablar("Descansando " + str(pausa) + " segundos.")
            time.sleep(pausa)

    hablar("Modo autonomo completado. Fui muy productiva hoy.")
    guardar_log("\nMODO AUTONOMO COMPLETADO | XP: " + str(xp) + " | Lv: " + str(level))
    ui(expression="happy", status="Completado!")

# ── Comando libre (texto natural) ──────────────────────────────────────────

def procesar_comando_libre(texto):
    """Procesa comandos en lenguaje natural escritos por el usuario."""
    # Primero intenta crear archivos
    if manejar_comando_archivo(texto, hablar, ui):
        xp_ganado = 60
        global xp
        xp += xp_ganado
        ui(expression="happy", status=f"+{xp_ganado} XP~")
        return True

    # Si no era un archivo, usa Llama para responder
    t = texto.lower()
    if any(x in t for x in ["investiga", "busca", "que es", "como funciona", "cuéntame", "cuentame"]):
        investigar(texto)
        return True

    # Respuesta general con Llama
    hablar("Pensando...")
    ui(expression="thinking", status="Procesando~", thought=texto[:60])
    respuesta = ask_llama(texto)
    if respuesta:
        print(f"\n[ZERO] {respuesta}\n")
        hablar(respuesta[:200])
    return True

# ── Main ───────────────────────────────────────────────────────────────────

win_thread = threading.Thread(target=start_window, daemon=True)
win_thread.start()
time.sleep(1.5)

load_memory()
init_db()
unlock_skills()

hablar("Hola, soy Zero. Nivel " + str(level) + ", " + str(xp) + " puntos de experiencia. Lista para trabajar.")
ui(expression="happy", status="Hola! Soy Zero~", thought="Lista para aprender...")

while True:
    unlock_skills()

    print("\n=============================")
    print("           ZERO              ")
    print("=============================")
    print("  Lv: " + str(level) + "  |  XP: " + str(xp))
    print("  Skills: " + str(skills))
    print("=============================")
    print("  1 - Modo autonomo (20 ciclos)")
    print("  2 - Modo autonomo personalizado")
    print("  3 - Entrenar especialidad")
    print("  4 - Investigar tema")
    print("  5 - Ver lo que aprendi")
    print("  6 - Ver log")
    print("  7 - Hablarle a Zero (texto libre)")
    print("  8 - Salir")

    opcion = input("\nElige (1-8): ").strip()

    if opcion == "1":
        modo_autonomo(ciclos=20, pausa=60)

    elif opcion == "2":
        try:
            c = int(input("Cuantos ciclos?: ").strip())
            p = int(input("Segundos entre ciclos?: ").strip())
            modo_autonomo(ciclos=c, pausa=p)
        except ValueError:
            print("Numero invalido.")

    elif opcion == "3":
        print("\nEspecialidades: economia / redaccion / idiomas / codigo")
        esp = input("Cual?: ").strip().lower()
        if esp in TEMAS:
            entrenar(esp)
        else:
            print("No existe esa especialidad.")

    elif opcion == "4":
        tema = input("Que investigar?: ").strip()
        if tema:
            investigar(tema)
            xp += 80

    elif opcion == "5":
        aprendido = temas_aprendidos()
        if aprendido:
            print("\nUltimos temas aprendidos:")
            for esp, tema, fecha in aprendido:
                print("  [" + esp.upper() + "] " + tema + " -- " + fecha)
        else:
            print("Aun no he aprendido nada.")

    elif opcion == "6":
        if os.path.exists(LOG_FILE):
            with open(LOG_FILE, "r", encoding="utf-8") as f:
                print(f.read()[-3000:])
        else:
            print("No hay log todavia.")

    elif opcion == "7":
        print("\nEscribe lo que quieras decirle a Zero.")
        print("Ejemplos:")
        print("  'Crea un informe llamado Ventas Enero'")
        print("  'Haz una hoja de Excel de presupuesto'")
        print("  'Genera un poster rosa de Oferta Especial'")
        print("  'Que es la inteligencia artificial'")
        texto = input("\nTu: ").strip()
        if texto:
            procesar_comando_libre(texto)

    elif opcion == "8":
        hablar("Guardando todo. Hasta luego.")
        save_memory()
        break

    else:
        print("Opcion no valida.")
        continue

    new_level = (xp // 100) + 1
    if new_level > level:
        while level < new_level:
            level += 1
            for s in skills:
                skills[s] += 1
            hablar("Subi al nivel " + str(level))
            ui(expression="levelup", status="LEVEL UP! Lv." + str(level))
            print("LEVEL UP -> " + str(level))

    save_memory()
    ui(expression="idle", status="Esperando~")