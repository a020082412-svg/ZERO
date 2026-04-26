"""
zero_archivos.py — Módulo completo de creación de archivos para Zero
Pon este archivo en la misma carpeta que main.py

En main.py agrega al inicio:
    from zero_archivos import manejar_comando_archivo

Y en tu bucle de comandos:
    if manejar_comando_archivo(texto, hablar, ui):
        continue

Frases que Zero entiende:
    "Crea un informe llamado 'Ventas Enero'"
    "Haz un documento Word sobre el proyecto"
    "Genera una carta"
    "Crea un Excel de presupuesto"
    "Haz una hoja de inventario"
    "Genera un poster de 'Oferta Especial' en rosa"
    "Crea un banner azul llamado 'Bienvenidos'"
"""

import os
import re
import datetime
import subprocess
from pathlib import Path

# ── Carpeta de salida ──────────────────────────────────────────────────────────
SALIDA = Path.home() / "Desktop" / "Zero_Archivos"
SALIDA.mkdir(parents=True, exist_ok=True)


def _nombre_archivo(nombre_base, extension):
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    nombre = nombre_base.strip().replace(" ", "_") or "archivo"
    return SALIDA / f"{nombre}_{ts}.{extension}"


def _abrir_archivo(ruta):
    try:
        os.startfile(ruta)
    except Exception:
        subprocess.Popen(["explorer", str(ruta)])


# ── WORD ───────────────────────────────────────────────────────────────────────
def crear_word(titulo="Documento", contenido="", tipo="general"):
    from docx import Document
    from docx.shared import Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    doc = Document()
    doc.styles["Normal"].font.name = "Segoe UI"
    doc.styles["Normal"].font.size = Pt(11)

    h = doc.add_heading(titulo, level=1)
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h.runs[0].font.color.rgb = RGBColor(0x7C, 0x3A, 0xED)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(f"Fecha: {datetime.date.today().strftime('%d/%m/%Y')}   |   Tipo: {tipo}")
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(0xA7, 0x8B, 0xFA)

    doc.add_paragraph()

    if contenido:
        for linea in contenido.split("\n"):
            linea = linea.strip()
            if not linea:
                doc.add_paragraph()
            elif linea.startswith("##"):
                doc.add_heading(linea.lstrip("# "), level=2)
            elif linea.startswith("-") or linea.startswith("•"):
                doc.add_paragraph(linea.lstrip("-• "), style="List Bullet")
            else:
                doc.add_paragraph(linea)
    else:
        doc.add_paragraph(f"[Contenido de {tipo} — generado por Zero]")

    doc.add_paragraph()
    pie = doc.add_paragraph()
    pie.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pr = pie.add_run("── Generado por Zero ──")
    pr.font.size = Pt(8)
    pr.font.color.rgb = RGBColor(0x81, 0x8C, 0xF8)

    ruta = _nombre_archivo(titulo, "docx")
    doc.save(ruta)
    return str(ruta)


# ── EXCEL ──────────────────────────────────────────────────────────────────────
def crear_excel(nombre="Tabla", columnas=None, datos=None, tipo="general"):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter

    DEFAULTS = {
        "presupuesto": ["Categoría","Descripción","Presupuesto ($)","Gasto Real ($)","Diferencia ($)"],
        "inventario":  ["ID","Producto","Categoría","Stock","Precio ($)","Total ($)"],
        "tareas":      ["ID","Tarea","Responsable","Prioridad","Estado","Fecha límite"],
        "facturación": ["#","Concepto","Cantidad","Precio unit. ($)","Subtotal ($)","IVA ($)","Total ($)"],
    }
    if columnas is None:
        columnas = DEFAULTS.get(tipo.lower(), ["Campo 1","Campo 2","Campo 3","Valor","Notas"])

    n_cols = len(columnas)
    thin   = Side(style="thin", color="C4B5FD")
    border = Border(top=thin, bottom=thin, left=thin, right=thin)

    wb = Workbook()
    ws = wb.active
    ws.title = nombre[:30]

    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=n_cols)
    tc = ws.cell(row=1, column=1, value=f"📊 {nombre}")
    tc.font = Font(bold=True, size=14, color="7C3AED", name="Segoe UI")
    tc.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 28

    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=n_cols)
    fc = ws.cell(row=2, column=1,
                 value=f"Generado por Zero — {datetime.date.today().strftime('%d/%m/%Y')}")
    fc.font = Font(size=8, color="A78BFA", italic=True, name="Segoe UI")
    fc.alignment = Alignment(horizontal="center")

    for ci, col in enumerate(columnas, 1):
        c = ws.cell(row=3, column=ci, value=col)
        c.font = Font(bold=True, color="FFFFFF", name="Segoe UI", size=10)
        c.fill = PatternFill("solid", fgColor="7C3AED")
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = border
        ws.column_dimensions[get_column_letter(ci)].width = max(len(col)+4, 14)
    ws.row_dimensions[3].height = 22

    filas = datos if datos else _datos_ejemplo(tipo, columnas, 5)
    for ri, fila in enumerate(filas, 4):
        alt = ri % 2 == 0
        for ci, valor in enumerate(fila, 1):
            c = ws.cell(row=ri, column=ci, value=valor)
            c.font = Font(name="Segoe UI", size=10)
            c.fill = PatternFill("solid", fgColor="F3F0FF" if alt else "FFFFFF")
            c.alignment = Alignment(vertical="center")
            c.border = border

    ft = len(filas) + 4
    ws.cell(row=ft, column=1, value="TOTAL").font = Font(bold=True, name="Segoe UI", color="7C3AED")
    for ci in range(2, n_cols+1):
        cl = get_column_letter(ci)
        c = ws.cell(row=ft, column=ci, value=f"=SUM({cl}4:{cl}{ft-1})")
        c.font = Font(bold=True, name="Segoe UI")
        c.fill = PatternFill("solid", fgColor="E9D5FF")
        c.border = border

    ws.freeze_panes = "A4"
    ruta = _nombre_archivo(nombre, "xlsx")
    wb.save(ruta)
    return str(ruta)


def _datos_ejemplo(tipo, columnas, n):
    import random
    hoy     = datetime.date.today()
    estados = ["Pendiente","En progreso","Completado","Cancelado"]
    priori  = ["Alta","Media","Baja"]
    filas   = []
    for i in range(1, n+1):
        fila = []
        for col in columnas:
            c = col.lower()
            if "id" in c or col.strip() == "#":
                fila.append(i)
            elif "fecha" in c:
                fila.append((hoy + datetime.timedelta(days=i*3)).strftime("%d/%m/%Y"))
            elif "estado" in c:
                fila.append(random.choice(estados))
            elif "prioridad" in c:
                fila.append(random.choice(priori))
            elif any(x in c for x in ["precio","gasto","presupuesto","total","subtotal","iva","unit","valor"]):
                fila.append(round(random.uniform(100, 9999), 2))
            elif any(x in c for x in ["cantidad","stock","cant"]):
                fila.append(random.randint(1, 100))
            else:
                fila.append(f"Ejemplo {i}")
        filas.append(fila)
    return filas


# ── DISEÑO / IMAGEN ────────────────────────────────────────────────────────────
def crear_diseño(titulo="Mi Diseño", subtitulo="",
                 tipo="poster", color_tema="morado", emoji="✨"):
    from PIL import Image, ImageDraw, ImageFont

    DIMS = {
        "poster":  (800,1100), "banner":  (1200,400), "tarjeta": (900,500),
        "story":   (700,1244), "portada": (900,500),  "flyer":   (800,1050),
    }
    w, h = DIMS.get(tipo.lower(), (800,600))

    PALETAS = {
        "morado":  ((124,58,237),(167,139,250),(255,255,255),(196,181,253)),
        "rosa":    ((219,39,119),(244,114,182),(255,255,255),(251,207,232)),
        "azul":    ((37,99,235), (96,165,250), (255,255,255),(191,219,254)),
        "verde":   ((5,150,105), (52,211,153), (255,255,255),(167,243,208)),
        "naranja": ((234,88,12), (251,146,60), (255,255,255),(254,215,170)),
        "oscuro":  ((15,23,42),  (30,41,59),   (255,255,255),(167,139,250)),
    }
    bg1, bg2, txt, acc = PALETAS.get(color_tema.lower(), PALETAS["morado"])

    img  = Image.new("RGB", (w,h), bg1)
    draw = ImageDraw.Draw(img)

    for y in range(h):
        t = y / h
        color = tuple(int(bg1[i]*(1-t)+bg2[i]*t) for i in range(3))
        draw.line([(0,y),(w,y)], fill=color)

    draw.ellipse([int(w*0.65),int(-h*0.1),int(w*1.2),int(h*0.4)], fill=bg2)
    draw.ellipse([int(-w*0.2),int(h*0.7), int(w*0.3),int(h*1.1)], fill=bg1)

    for i in range(3):
        m = 18+i*4
        draw.rectangle([m,m,w-m,h-m], outline=acc, width=1)

    def get_font(size):
        for f in [
            "segoeuib.ttf","segoeui.ttf","arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ]:
            try:
                return ImageFont.truetype(f, size)
            except:
                pass
        return ImageFont.load_default()

    draw.text((w//2,int(h*0.28)), emoji,
              font=get_font(min(w,h)//8), fill=txt, anchor="mm")

    font_t = get_font(min(w//max(len(titulo)//4+3,1), w//8, 72))
    draw.text((w//2+3,int(h*0.50)+3), titulo.upper(), font=font_t, fill=(0,0,0), anchor="mm")
    draw.text((w//2,  int(h*0.50)),   titulo.upper(), font=font_t, fill=txt,     anchor="mm")

    if subtitulo:
        draw.text((w//2,int(h*0.65)), subtitulo,
                  font=get_font(max(w//22,20)), fill=acc, anchor="mm")

    draw.rectangle([26,26,26+len(tipo)*10+20,52], fill=(0,0,0))
    draw.text((36,39), tipo.upper(), font=get_font(max(w//40,14)), fill=acc, anchor="lm")

    draw.line([(int(w*0.3),int(h*0.88)),(int(w*0.7),int(h*0.88))], fill=acc, width=1)
    draw.text((w//2,int(h*0.93)), "── Generado por Zero ──",
              font=get_font(max(w//55,12)), fill=acc, anchor="mm")

    ruta = _nombre_archivo(titulo, "png")
    img.save(ruta, "PNG")
    return str(ruta)


# ── DETECTOR DE INTENCIÓN ──────────────────────────────────────────────────────
def _detectar(texto):
    t = texto.lower()
    if not any(x in t for x in ["crea","crear","haz","hacer","genera","generar","necesito","quiero"]):
        return None

    titulo = _extraer_titulo(texto)

    if any(x in t for x in ["word","documento","doc","carta","informe","reporte","currículum","curriculum"]):
        subtipo = ("informe"    if any(x in t for x in ["informe","reporte"]) else
                   "carta"      if "carta"      in t else
                   "currículum" if any(x in t for x in ["currículum","curriculum"]) else "general")
        return {"tipo":"word", "titulo":titulo or "Documento", "subtipo":subtipo, "contenido":texto}

    if any(x in t for x in ["excel","hoja","tabla","xlsx","inventario","presupuesto","factura"]):
        subtipo = ("presupuesto" if "presupuesto" in t else
                   "inventario"  if "inventario"  in t else
                   "tareas"      if "tarea"        in t else
                   "facturación" if "factura"      in t else "general")
        return {"tipo":"excel", "nombre":titulo or "Tabla", "subtipo":subtipo}

    if any(x in t for x in ["diseño","poster","póster","banner","flyer","tarjeta","imagen","canva","portada","story"]):
        tipo_d = ("banner"  if "banner"  in t else
                  "flyer"   if "flyer"   in t else
                  "tarjeta" if "tarjeta" in t else
                  "story"   if any(x in t for x in ["story","historia"]) else
                  "portada" if "portada" in t else "poster")
        color  = ("rosa"    if any(x in t for x in ["rosa","pink"])         else
                  "azul"    if any(x in t for x in ["azul","blue"])         else
                  "verde"   if any(x in t for x in ["verde","green"])       else
                  "naranja" if "naranja" in t                                else
                  "oscuro"  if any(x in t for x in ["oscuro","negro","dark"]) else "morado")
        return {"tipo":"diseño", "titulo":titulo or "Mi Diseño", "subtipo":tipo_d, "color":color}

    return None


def _extraer_titulo(texto):
    for patron in [
        r'llamado[s]?\s+"([^"]+)"', r"llamado[s]?\s+'([^']+)'",
        r'llamado[s]?\s+(\w[\w\s]{1,25})',
        r'sobre\s+"?([^",\.]{3,30})"?',
        r'de\s+"([^"]+)"',
    ]:
        m = re.search(patron, texto, re.IGNORECASE)
        if m:
            return m.group(1).strip().title()
    return ""


# ── PUNTO DE ENTRADA PRINCIPAL ─────────────────────────────────────────────────
def manejar_comando_archivo(texto, hablar_fn=None, ui_fn=None):
    """
    Llama esto desde main.py:
        if manejar_comando_archivo(texto, hablar, ui):
            continue
    """
    cmd = _detectar(texto)
    if cmd is None:
        return False

    def _ui(**kwargs):
        if ui_fn: ui_fn(**kwargs)

    def _hablar(msg):
        if hablar_fn: hablar_fn(msg)

    tipo = cmd["tipo"]

    if tipo == "word":
        _ui(expression="working", status="Creando Word... ✍️", thought="Generando .docx")
        try:
            ruta = crear_word(cmd["titulo"], cmd.get("contenido",""), cmd["subtipo"])
            _ui(expression="happy", status="¡Word listo! 📄", thought=f"Guardado: {ruta}")
            _hablar(f"Listo, creé el documento {cmd['titulo']}. Lo abrí en tu escritorio.")
            _abrir_archivo(ruta)
        except Exception as e:
            _ui(expression="thinking", status="Error al crear Word", thought=str(e))

    elif tipo == "excel":
        _ui(expression="working", status="Creando Excel... 📊", thought="Generando .xlsx")
        try:
            ruta = crear_excel(cmd["nombre"], tipo=cmd["subtipo"])
            _ui(expression="happy", status="¡Excel listo! 📊", thought=f"Guardado: {ruta}")
            _hablar(f"Listo, creé la hoja {cmd['nombre']}. La abrí en tu escritorio.")
            _abrir_archivo(ruta)
        except Exception as e:
            _ui(expression="thinking", status="Error al crear Excel", thought=str(e))

    elif tipo == "diseño":
        _ui(expression="working", status="Creando diseño... 🎨", thought="Generando PNG")
        try:
            ruta = crear_diseño(cmd["titulo"], tipo=cmd["subtipo"], color_tema=cmd["color"])
            _ui(expression="happy", status="¡Diseño listo! 🎨", thought=f"Guardado: {ruta}")
            _hablar(f"Listo, creé el diseño {cmd['titulo']}. Lo abrí en tu escritorio.")
            _abrir_archivo(ruta)
        except Exception as e:
            _ui(expression="thinking", status="Error al crear diseño", thought=str(e))

    return True