#!/usr/bin/env python3
"""Genera la presentación de apoyo de 6 láminas para el EFT de SIGRIF.

Fuente editable: este script + el PPTX resultante.
Uso: python3 presentacion_capsula/build_deck.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageOps
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent / "SIGRIF_Capsula_EFT.pptx"
TMP = Path("/tmp/opencode/sigrif_deck")
TMP.mkdir(parents=True, exist_ok=True)

# Paleta
BG = RGBColor(0x0A, 0x0E, 0x0D)
PANEL = RGBColor(0x12, 0x19, 0x16)
PANEL2 = RGBColor(0x18, 0x22, 0x1C)
TEXT = RGBColor(0xF3, 0xF6, 0xF0)
MUTED = RGBColor(0x9B, 0xA7, 0x9E)
LIME = RGBColor(0xD7, 0xFF, 0x3E)
ORANGE = RGBColor(0xFF, 0x8A, 0x4C)
BLUE = RGBColor(0x76, 0xBC, 0xE8)
RED = RGBColor(0xFF, 0x6B, 0x6B)
LINE = RGBColor(0x2B, 0x36, 0x2F)

FONT = "Noto Sans"
W, H = 13.333, 7.5


def set_text(
    tf,
    text: str,
    size: float,
    color: RGBColor = TEXT,
    bold: bool = False,
    align=PP_ALIGN.LEFT,
    line_spacing: float = 1.0,
    space_after: float = 0,
):
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.TOP
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    p.space_after = Pt(space_after)
    run = p.add_run()
    run.text = text
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color


def add_textbox(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str,
    size: float,
    color: RGBColor = TEXT,
    bold: bool = False,
    align=PP_ALIGN.LEFT,
    line_spacing: float = 1.0,
):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    set_text(box.text_frame, text, size, color, bold, align, line_spacing)
    return box


def add_rect(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    fill: RGBColor = PANEL,
    line: RGBColor | None = None,
    radius: bool = True,
    line_width: float = 1.0,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(line_width)
    if radius:
        try:
            shape.adjustments[0] = 0.06
        except Exception:
            pass
    return shape


def add_bg(slide):
    add_rect(slide, 0, 0, W, H, BG, None, radius=False)


def add_header(slide, kicker: str, title: str, subtitle: str | None = None):
    add_textbox(slide, 0.62, 0.32, 7.5, 0.28, "SIGRIF · EFT 2026", 10.5, MUTED, True)
    add_textbox(slide, 10.9, 0.32, 1.9, 0.28, "EQUIPO 7", 10.5, MUTED, True, PP_ALIGN.RIGHT)
    add_rect(slide, 0.62, 0.62, 12.1, 0.012, LINE, None, radius=False)
    add_textbox(slide, 0.62, 0.82, 11.8, 0.3, kicker.upper(), 11, LIME, True)
    add_textbox(slide, 0.62, 1.12, 11.9, 0.62, title, 30, TEXT, True, line_spacing=0.95)
    if subtitle:
        add_textbox(slide, 0.62, 1.74, 11.8, 0.34, subtitle, 12.5, MUTED, False)


def add_footer(slide, n: int, source: str = ""):
    add_rect(slide, 0.62, 7.03, 12.1, 0.01, LINE, None, radius=False)
    add_textbox(slide, 0.62, 7.1, 8.6, 0.22, source, 8.5, MUTED)
    add_textbox(slide, 11.9, 7.1, 0.8, 0.22, f"{n:02d} / 06", 9, MUTED, True, PP_ALIGN.RIGHT)


def add_chip(slide, x, y, w, h, text, fill=PANEL2, color=TEXT, size=11, bold=True):
    add_rect(slide, x, y, w, h, fill, None)
    add_textbox(slide, x + 0.12, y + 0.08, w - 0.24, h - 0.12, text, size, color, bold,
                PP_ALIGN.CENTER)


def add_arrow(slide, x1, y1, x2, y2, color=LIME, width=1.6):
    connector = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2)
    )
    connector.line.color.rgb = color
    connector.line.width = Pt(width)
    ln = connector.line._get_or_add_ln()
    tail = ln.makeelement(
        "{http://schemas.openxmlformats.org/drawingml/2006/main}tailEnd",
        {"type": "triangle", "w": "med", "len": "med"},
    )
    ln.append(tail)


def add_cover_image(slide, path: Path, x, y, w, h, centering=(0.5, 0.5)):
    img = Image.open(path).convert("RGB")
    fitted = ImageOps.fit(
        img, (round(w * 260), round(h * 260)), Image.Resampling.LANCZOS, centering=centering
    )
    tmp = TMP / f"cover_{path.stem}.jpg"
    fitted.save(tmp, quality=92)
    pic = slide.shapes.add_picture(str(tmp), Inches(x), Inches(y), Inches(w), Inches(h))
    return pic


def bullet_block(slide, x, y, w, h, items, size=12.5, color=TEXT, bullet_color=LIME,
                 gap=5):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        p.line_spacing = 1.05
        r1 = p.add_run()
        r1.text = "▸  "
        r1.font.name = FONT
        r1.font.size = Pt(size)
        r1.font.color.rgb = bullet_color
        r1.font.bold = True
        r2 = p.add_run()
        r2.text = item
        r2.font.name = FONT
        r2.font.size = Pt(size)
        r2.font.color.rgb = color
    return box


def notes(slide, text: str):
    slide.notes_slide.notes_text_frame.text = text


# ---------------------------------------------------------------------------
prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
blank = prs.slide_layouts[6]

# ---------------------------------------------------------------------------
# 01 · Portada / problema y valor
slide = prs.slides.add_slide(blank)
add_bg(slide)

add_textbox(slide, 0.62, 0.55, 5.8, 0.3, "PROTOTIPO ACADÉMICO · ITY1102", 11, LIME, True)
add_textbox(slide, 0.62, 1.12, 6.7, 1.9,
            "Riesgo de incendios,\npriorizado.", 46, TEXT, True, line_spacing=0.92)
add_textbox(slide, 0.62, 3.02, 6.35, 1.0,
            "De datos dispersos a una decisión operativa\nexplicable, con evidencia y acciones concretas.",
            18, MUTED, False, line_spacing=1.15)

stats = [("563", "zonas"), ("38", "comunas"), ("24.596", "celdas H3")]
for i, (num, label) in enumerate(stats):
    x = 0.62 + i * 2.12
    add_rect(slide, x, 4.55, 1.92, 1.0, PANEL, LINE)
    add_textbox(slide, x + 0.14, 4.64, 1.6, 0.38, num, 20, LIME, True)
    add_textbox(slide, x + 0.14, 5.06, 1.6, 0.24, label, 10, MUTED, False)

add_textbox(slide, 0.62, 5.95, 6.4, 0.5,
            "Un mapa, una evaluación explicada, alertas y reportes.\nNo reemplaza a CONAF ni SENAPRED.",
            12.5, TEXT, False, line_spacing=1.2)
add_textbox(slide, 0.62, 6.62, 6.4, 0.3,
            "sigrif-valparaiso.duckdns.org", 11.5, LIME, True)

add_rect(slide, 7.48, 0.55, 5.28, 6.3, PANEL2, LINE)
add_cover_image(slide, ROOT / "docs/evidencias/mapa/08_mapa_alto.png", 7.6, 0.68, 5.04, 3.5,
                centering=(0.5, 0.5))
add_textbox(slide, 7.6, 4.26, 5.04, 0.24,
            "Sector Tranque de la Luz · nivel Alto", 10, MUTED, False, PP_ALIGN.RIGHT)
add_rect(slide, 7.6, 4.62, 5.04, 1.5, RGBColor(0x1E, 0x2A, 0x22), LIME, line_width=1.2)
add_textbox(slide, 7.78, 4.74, 2.4, 0.24, "P(Alto)", 9, LIME, True)
add_textbox(slide, 7.78, 4.94, 2.4, 0.5, "1,00", 28, TEXT, True)
add_textbox(slide, 10.0, 4.78, 2.45, 0.3, "5 acciones", 14, LIME, True, PP_ALIGN.RIGHT)
add_textbox(slide, 10.0, 5.08, 2.45, 0.3, "prescriptivas", 10, TEXT, False, PP_ALIGN.RIGHT)
add_textbox(slide, 7.78, 5.6, 4.65, 0.35,
            "Evaluación real registrada · 16-11-2026", 9, MUTED)
notes(slide, "Fuente: docs/evidencias/mapa/08_mapa_alto.png (16-11-2026). "
             "Cifras base: 563 zonas, 38 comunas, 24.596 celdas H3 res 8.")

# ---------------------------------------------------------------------------
# 02 · Arquitectura
slide = prs.slides.add_slide(blank)
add_bg(slide)
add_header(slide, "Arquitectura desplegada", "Una EC2 con Docker Compose, no un clúster",
           "Nginx, API, IA, ingesta y PostGIS en el mismo host; identidad, mensajería, almacenamiento y OCR son servicios administrados.")

# Diagrama
boxes = [
    ("Usuario", "operador · HTTPS", 0.55, 2.05, 1.32, 0.78, PANEL2, TEXT),
    ("Nginx + React", "SPA · TLS · upstream", 2.22, 2.05, 1.62, 0.78, PANEL2, TEXT),
    ("API FastAPI", "AI Gateway · reglas", 4.20, 2.05, 1.72, 0.78, PANEL2, TEXT),
    ("Servicio IA", "RF · OCR · consume SQS", 6.28, 2.05, 1.62, 0.78, PANEL2, TEXT),
    ("Ingesta DMC", "cada 15 min · Open-Meteo", 2.22, 3.62, 1.62, 0.78, PANEL2, TEXT),
    ("PostGIS 16", "563 zonas · historial", 4.20, 3.62, 1.72, 0.78, PANEL2, TEXT),
    ("Observabilidad", "Prometheus + Grafana", 6.28, 3.62, 1.62, 0.78, PANEL2, TEXT),
]
for title, sub, x, y, w, h, fill, color in boxes:
    add_rect(slide, x, y, w, h, fill, LINE)
    add_textbox(slide, x + 0.12, y + 0.12, w - 0.24, 0.24, title, 11.5, color, True)
    add_textbox(slide, x + 0.12, y + 0.38, w - 0.24, 0.3, sub, 8.5, MUTED, False)

add_arrow(slide, 1.87, 2.44, 2.18, 2.44)
add_arrow(slide, 3.84, 2.44, 4.16, 2.44)
add_arrow(slide, 5.92, 2.44, 6.24, 2.44)
add_arrow(slide, 5.06, 2.85, 5.06, 3.58)
add_arrow(slide, 6.30, 2.83, 5.96, 3.58)
add_arrow(slide, 3.84, 4.01, 4.16, 4.01)
add_arrow(slide, 7.09, 2.87, 7.09, 3.58, MUTED, 1.2)
add_arrow(slide, 3.03, 4.40, 3.03, 4.92, LIME, 1.2)
add_textbox(slide, 3.10, 4.55, 1.5, 0.2, "lectura.creada", 7.5, LIME, True)
add_textbox(slide, 7.16, 3.1, 1.2, 0.2, "scrape", 7.5, MUTED, False)

add_rect(slide, 0.55, 4.95, 9.18, 0.62, RGBColor(0x1E, 0x2A, 0x22), LIME, line_width=1.2)
add_textbox(slide, 0.72, 5.08, 8.85, 0.3,
            "AWS administrado: Cognito · SNS/SQS · S3 · Bedrock · CloudWatch · Budgets",
            11, TEXT, True)

# Panel derecho
add_rect(slide, 9.95, 2.05, 2.78, 4.55, PANEL, LINE)
add_textbox(slide, 10.12, 2.2, 2.45, 0.25, "DESPLIEGUE VIGENTE", 9.5, LIME, True)
facts = [
    ("EC2 t3.small", "Amazon Linux 2023"),
    ("20 GB gp3", "EBS cifrado"),
    ("us-east-2", "VPC default"),
    ("blue", "sigrif-backend:fase2"),
    ("Nginx", "TLS + blue-green"),
    ("SSM", "sin SSH"),
    ("Sin ECS/Fargate", "ni ALB, RDS o ECR"),
]
y = 2.58
for a, b in facts:
    add_textbox(slide, 10.12, y, 2.45, 0.2, a, 11, TEXT, True)
    add_textbox(slide, 10.12, y + 0.2, 2.45, 0.2, b, 8.5, MUTED)
    y += 0.55

add_footer(slide, 2, "Fuente: docker-compose.prod.yml, nginx/nginx.prod.https.conf, "
                     "scripts/bluegreen_deploy.sh y /api/v1/version (29-11-2026).")
notes(slide, "El diagrama resume la vista de contenedores. La fuente completa está en "
             "docs/diagramas/02_contenedores_c4.png y 04_despliegue_c4.png. "
             "No hay ECS/Fargate desplegado; infra/ es arquitectura objetivo.")

# ---------------------------------------------------------------------------
# 03 · IA y datos
slide = prs.slides.add_slide(blank)
add_bg(slide)
add_header(slide, "IA y datos", "Un modelo simple, explícito y acotado",
           "Random Forest de seis variables; en producción se alimenta con DMC real y capas de CONAF, SRTM e incendios históricos.")

add_rect(slide, 0.55, 2.0, 5.85, 4.7, PANEL, LINE)
add_textbox(slide, 0.8, 2.18, 5.4, 0.24, "MODELO OPERATIVO", 9.5, LIME, True)
add_textbox(slide, 0.8, 2.46, 5.4, 0.45, "random-forest-0.2.0", 23, TEXT, True)

vars_ = ["Temperatura", "Humedad", "Viento", "Vegetación", "Incendios", "Pendiente"]
for i, v in enumerate(vars_):
    row, col = divmod(i, 3)
    add_chip(slide, 0.8 + col * 1.75, 3.12 + row * 0.48, 1.62, 0.36, v, PANEL2, TEXT, 8.8)

metrics = [("0,875", "Accuracy"), ("0,8644", "Macro F1"), ("0,8761", "Weighted F1")]
for i, (num, label) in enumerate(metrics):
    x = 0.8 + i * 1.73
    add_textbox(slide, x, 4.28, 1.6, 0.48, num, 24, LIME, True)
    add_textbox(slide, x, 4.8, 1.6, 0.22, label, 9.5, MUTED, False)
add_textbox(slide, 0.8, 5.3, 5.25, 0.55,
            "3.000 registros sintéticos · 2.400 train / 600 test\nCV 5-fold: 0,876 ± 0,0124 · semilla 42",
            10.5, TEXT, False, line_spacing=1.25)
add_textbox(slide, 0.8, 6.28, 5.3, 0.28,
            "Fuente: ml/metrics.json y ml/model_metadata.json", 8.5, MUTED)

add_rect(slide, 6.75, 2.0, 5.95, 4.7, PANEL, LINE)
add_textbox(slide, 6.98, 2.18, 5.5, 0.24, "DATOS QUE ALIMENTAN EL SISTEMA", 9.5, LIME, True)
data_rows = [
    ("DMC Red EMA", "Fuente principal cada 15 min; Open-Meteo de respaldo."),
    ("CONAF + SRTM", "Catastro 2019, incendios 2010–2025 y pendiente 30 m."),
    ("563 zonas", "38 comunas; 24.596 celdas H3 res 8; 1.978 polígonos."),
    ("51 / 563", "Zonas con población municipal; el resto se muestra sin dato."),
]
y = 2.56
for title, body in data_rows:
    add_rect(slide, 6.98, y + 0.04, 0.07, 0.55, LIME, None, radius=False)
    add_textbox(slide, 7.18, y, 5.25, 0.24, title, 11.5, TEXT, True)
    add_textbox(slide, 7.18, y + 0.23, 5.25, 0.3, body, 9.2, MUTED)
    y += 0.73

add_rect(slide, 6.98, 5.55, 5.45, 0.88, RGBColor(0x2A, 0x1D, 0x14), ORANGE)
add_textbox(slide, 7.14, 5.65, 5.15, 0.68,
            "Etiquetas académicas: 0,875 valida la regla de entrenamiento,\nno el riesgo real. El modelo CRISP-DM es experimental y no operativo.",
            9.5, TEXT, False, line_spacing=1.2)

add_footer(slide, 3, "Fuente: ml/metrics.json, ml/model_metadata.json, README §8; "
                     "cobertura de población según /api/v1/ops/priority.")
notes(slide, "No afirmar que el modelo predice incendios reales ni que el CRISP-DM "
             "está operativo. Las etiquetas son académicas.")

# ---------------------------------------------------------------------------
# 04 · Operación y seguridad
slide = prs.slides.add_slide(blank)
add_bg(slide)
add_header(slide, "Operación y seguridad", "Roles, TLS y observabilidad en el mismo flujo",
           "La demo no solo predice: autentica, limita, registra, alerta y se puede desplegar sin cortar el servicio.")

add_rect(slide, 0.55, 2.0, 5.95, 2.6, PANEL, LINE)
add_textbox(slide, 0.78, 2.15, 5.5, 0.24, "SEGURIDAD", 9.5, LIME, True)
bullet_block(slide, 0.78, 2.44, 5.45, 2.05, [
    "Cognito + JWT RS256; grupos usuarios / operadores.",
    "401 sin token; 403 si falta el grupo operadores.",
    "TLS 1.2/1.3, HSTS y cabeceras de seguridad.",
    "Rate limit 10 r/s por IP; /metrics solo localhost.",
    "SSM sin SSH; IMDSv2; app no root.",
    "Secretos en SSM; S3 privado, cifrado y versionado.",
], size=10.8, gap=3)
add_textbox(slide, 0.78, 4.16, 5.4, 0.2, "El usuario público solo puede leer.", 8.5, MUTED, False)

add_rect(slide, 6.85, 2.0, 5.85, 2.6, PANEL, LINE)
add_textbox(slide, 7.08, 2.15, 5.4, 0.24, "OPERACIÓN", 9.5, LIME, True)
bullet_block(slide, 7.08, 2.44, 5.35, 2.05, [
    "Prometheus + Grafana: 10 paneles de operación.",
    "CloudWatch: 5 grupos de logs y alarmas de CPU/status.",
    "/operaciones: frescura, cola SQS, drift PSI y fuentes.",
    "Blue-green: health → upstream → X-App-Color → stop.",
    "CI: ruff, mypy, pytest, bandit y pip-audit.",
    "Alertas y acciones con responsable e historial.",
], size=10.8, gap=3)
add_textbox(slide, 7.08, 4.16, 5.35, 0.2, "Grafana y /operaciones exigen grupo operadores.", 8.5, MUTED, False)

add_textbox(slide, 0.55, 4.78, 7.4, 0.24, "DASHBOARD SIGRIF · OPERACIÓN", 9.5, LIME, True)
add_rect(slide, 0.55, 5.03, 6.55, 1.85, PANEL2, LINE)
add_cover_image(slide, ROOT / "docs/evidencias/operacion/09_grafana_dashboard.png",
                0.62, 5.09, 6.41, 1.73, centering=(0.5, 0.52))

add_rect(slide, 7.3, 5.03, 5.4, 1.85, RGBColor(0x1E, 0x2A, 0x22), LIME, line_width=1.2)
add_textbox(slide, 7.5, 5.16, 4.95, 0.24, "BLUE-GREEN VERIFICADO", 9.5, LIME, True)
add_textbox(slide, 7.5, 5.46, 4.95, 0.85,
            "Color activo: blue\nImagen: sigrif-backend:fase2\nModelo: random-forest-0.2.0",
            11, TEXT, True, line_spacing=1.25)
add_textbox(slide, 7.5, 6.38, 4.95, 0.35,
            "Verificado 29-11-2026. Si falla la verificación, Nginx restaura el color anterior.",
            8, MUTED, False, line_spacing=1.1)

add_footer(slide, 4, "Fuente: auth.py, nginx.prod.https.conf, docker-compose.prod.yml, "
                     "observability/ y /api/v1/version (29-11-2026) · captura 16-11-2026.")
notes(slide, "El panel de Grafana de la captura tiene datos del 16-11-2026; no prometer "
             "cifras en vivo. El color blue y la imagen fase2 se verificaron el 29-11-2026.")

# ---------------------------------------------------------------------------
# 05 · Resultados
slide = prs.slides.add_slide(blank)
add_bg(slide)
add_header(slide, "Resultados", "Lo que está funcionando hoy",
           "Cifras verificadas del sistema desplegado. Sin proyecciones ni usuarios inventados.")

cards = [
    ("563 / 38", "zonas / comunas cubiertas", "38/38 comunas de la Región"),
    ("24.596", "celdas H3 resolución 8", "1.978 polígonos forestales"),
    ("233 + 38", "pruebas backend + frontend", "2 omitidas · 80,06 % cobertura backend"),
    ("0,875", "accuracy del modelo", "Macro F1 0,8644 · Weighted 0,8761"),
    ("blue", "blue-green activo", "sigrif-backend:fase2"),
    ("< 2 s", "p95 en la verificación", "health 200 · 563 zonas · stale=false"),
]
for i, (num, label, sub) in enumerate(cards):
    row, col = divmod(i, 3)
    x = 0.55 + col * 4.12
    y = 1.95 + row * 2.02
    add_rect(slide, x, y, 3.9, 1.82, PANEL, LINE)
    add_textbox(slide, x + 0.2, y + 0.16, 3.5, 0.2, label.upper(), 8.5, MUTED, True)
    add_textbox(slide, x + 0.2, y + 0.4, 3.5, 0.58, num, 28, LIME, True)
    add_textbox(slide, x + 0.2, y + 1.12, 3.5, 0.55, sub, 9.5, TEXT, False, line_spacing=1.15)

add_textbox(slide, 0.55, 6.05, 12.1, 0.32,
            "Verificación 29-11-2026 03:48 CLT · commit cf15259 · ingesta DMC hace 18 min · 0 alertas activas",
            10, TEXT, True)
add_textbox(slide, 0.55, 6.38, 12.1, 0.3,
            "La línea base era 195 backend; la matriz ampliada de robustez y metamórficas llegó a 233 aprobadas + 2 omitidas y 80,06 % de cobertura.",
            9, MUTED)
add_textbox(slide, 0.55, 6.66, 12.1, 0.22,
            "No se incluyen métricas de usuarios, ahorro ni impacto: no fueron medidas.",
            8.5, MUTED)

add_footer(slide, 5, "Fuente: /api/v1/status y /api/v1/version (29-11-2026), ml/metrics.json, "
                     "docs/evidencias/salidas/verificacion_2026-11-29.txt.")
notes(slide, "195 es la medición base de la entrega; 197 incluye las pruebas nuevas de "
             "robustez/metamórficas. No inventar usuarios ni ahorro.")

# ---------------------------------------------------------------------------
# 06 · Continuidad
slide = prs.slides.add_slide(blank)
add_bg(slide)
add_header(slide, "Continuidad", "De prototipo académico a operación real",
           "Lo que falta no se esconde: se declara, se prioriza y se convierte en hoja de ruta.")

add_rect(slide, 0.55, 2.0, 6.0, 3.85, PANEL, LINE)
add_textbox(slide, 0.8, 2.15, 5.5, 0.24, "LÍMITES DE HOY", 9.5, ORANGE, True)
bullet_block(slide, 0.8, 2.48, 5.5, 3.15, [
    "Una sola EC2 y PostGIS en el host: sin alta disponibilidad.",
    "Sin backup automático de la base; S3 guarda modelo y bundles.",
    "Etiquetas académicas y población en 51/563 zonas.",
    "Modelo CRISP-DM experimental, no operativo.",
    "Deploy automático bloqueado por SCP; se usa SSM.",
    "Sin WAF, sin Alembic y sin rotación formal de credenciales.",
], size=11, gap=7, bullet_color=ORANGE)

add_rect(slide, 6.8, 2.0, 5.9, 3.85, PANEL, LINE)
add_textbox(slide, 7.03, 2.15, 5.4, 0.24, "SIGUIENTES PASOS", 9.5, LIME, True)
steps = [
    ("01", "Validar con CONAF/SENAPRED", "Etiquetas y umbrales con datos oficiales."),
    ("02", "RDS + backups + Alembic", "Persistencia administrada y migraciones."),
    ("03", "ECS/ALB o Multi-AZ", "Alta disponibilidad y despliegue sin host único."),
    ("04", "Completar población y capas", "Censo, colegios, hospitales, rutas e hidrantes."),
]
y = 2.5
for num, title, body in steps:
    add_textbox(slide, 7.03, y, 0.45, 0.3, num, 13, LIME, True)
    add_textbox(slide, 7.5, y, 4.95, 0.24, title, 11.5, TEXT, True)
    add_textbox(slide, 7.5, y + 0.22, 4.95, 0.25, body, 9, MUTED)
    y += 0.8

add_rect(slide, 0.55, 6.05, 12.15, 0.72, RGBColor(0x1E, 0x2A, 0x22), LIME, line_width=1.2)
add_textbox(slide, 0.78, 6.16, 7.6, 0.24,
            "No reemplaza a CONAF ni SENAPRED · prototipo académico", 10.5, TEXT, True)
add_textbox(slide, 8.5, 6.16, 4.0, 0.24,
            "sigrif-valparaiso.duckdns.org", 10.5, LIME, True, PP_ALIGN.RIGHT)
add_textbox(slide, 0.78, 6.42, 11.7, 0.22,
            "github.com/mtgutierrezh/sigrif-demo · Equipo 7: Matías Gutiérrez, David Larenas, Víctor Mena",
            8.5, MUTED)

add_footer(slide, 6, "Fuente: README §14, docs/arquitectura/ARQUITECTURA.md §11 y "
                     "infra/free-tier/README.md.")
notes(slide, "Cerrar con honestidad: los límites son parte del diseño. No prometer "
             "producción ni alta disponibilidad para el EFT.")

prs.save(OUT)
print(f"OK: {OUT}")
