"""
Lúa Design Backend - Arquitectura limpia para Vercel (Serverless)
Compatible con SEO técnico, GEO y buenas prácticas de seguridad.
"""

from datetime import datetime
from html import escape
import json
import os
import re
import sys
import time
from typing import Dict, List, Optional
import urllib.parse

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from loguru import logger
from pydantic import BaseModel, Field, validator

# ═══════════════════════════════════════════
# LOGS (compatibles con Vercel serverless)
# ═══════════════════════════════════════════

logger.remove()
logger.add(sys.stderr, level="INFO")

# ═══════════════════════════════════════════
# CONFIGURACIÓN Y SEGURIDAD
# ═══════════════════════════════════════════

SITE_URL = "https://www.luadesign.co"
WHATSAPP_NUMBER = "573168331986"
API_SECRET_KEY = os.getenv("LUA_API_KEY", "")
FREE_SHIPPING_THRESHOLD = 350000

ALLOWED_ORIGINS = [
    "https://www.luadesign.co",
    "https://luadesign.co",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]


def get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def verify_api_key(request: Request):
    """
    Si LUA_API_KEY está configurada en Vercel, exige coincidencia en X-API-Key.
    Nota: Para formularios públicos desde navegador, el control real es
    Rate Limiting + Honeypot + validación + CORS (nunca quemar secretos en JS).
    """
    if not API_SECRET_KEY:
        return
    api_key = request.headers.get("X-API-Key", "")
    if api_key != API_SECRET_KEY:
        logger.warning(f"Acceso no autorizado desde {get_client_ip(request)}")
        raise HTTPException(status_code=401, detail="Acceso no autorizado.")


# ═══════════════════════════════════════════
# APP
# ═══════════════════════════════════════════

app = FastAPI(
    title="Lúa Design API",
    version="2.7.0",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

# ═══════════════════════════════════════════
# PÁGINAS INDEXABLES Y CATÁLOGO
# ═══════════════════════════════════════════

SITE_PAGES = [
    {"path": "/", "changefreq": "weekly", "priority": "1.0"},
]

ANTIA_SHINE_GALLERY = [
    {"color": "Plomo", "image": "/images/products/antia_shine/antiaplomo.jpg"},
    {"color": "Plata", "image": "/images/products/antia_shine/antiaplata.jpg"},
    {"color": "Bronce", "image": "/images/products/antia_shine/anthiabronce.jpg"},
    {"color": "Dorado", "image": "/images/products/antia_shine/antiadorado.jpg"},
    {"color": "Negro", "image": "/images/products/antia_shine/antianegro.jpg"},
    {"color": "Palo de rosa", "image": "/images/products/antia_shine/antiapaloderosa.jpg"},
]

ANTIA_SHINE_FULL_DESC = (
    "✨ ANTÍA SHINE by Lúa ✨\n"
    "Un diseño que ilumina cualquier look. Bolso tejido a mano, diseño artesanal, "
    "brillo y elegancia en una sola pieza.\n"
    "Disponible en 6 tonos, que puedes combinar para crear una versión única a tu estilo.\n"
    "Material: trapillo metalizado.\n"
    "Elaboración: 100% hecho a mano en Cali, Colombia.\n"
    "Envíos gratis desde $350.000 a toda Colombia y envíos especiales a Estados Unidos y Panamá."
)

ANTIA_GALLERY = [
    {"color": "Burdeos", "image": "/images/products/antia/burdeos.jpg"},
    {"color": "Negro", "image": "/images/products/antia/negro.jpg"},
    {"color": "Negro y gris", "image": "/images/products/antia/negroygris.jpg"},
    {"color": "Terracota y chocolate", "image": "/images/products/antia/terracotaychocolate.jpg"},
    {"color": "Vainilla", "image": "/images/products/antia/vainilla.jpg"},
]

ANTIA_FULL_DESC = (
    "ANTÍA | Lúa\n"
    "Un diseño que combina creatividad, textura y elegancia. ✨\n"
    "ANTÍA es un bolso tejido a mano en crochet, con detalles que lo hacen único y una personalidad que no pasa desapercibida.\n"
    "Su diseño permite jugar con los colores: puedes elegirlo en un solo tono o combinar diferentes tonalidades para crear una pieza que refleje tu estilo.\n"
    "Cada ANTÍA es una creación artesanal, tejida con dedicación y el sello único de Lúa. 🤍\n"
    "Tú eliges los colores, Lúa lo teje para ti."
)

MACARENA_GALLERY = [
    {"color": "Negro", "image": "/images/products/macarena/negro.jpg"},
    {"color": "Crema", "image": "/images/products/macarena/marfil.jpg"},
    {"color": "Verde salvia", "image": "/images/products/macarena/verdesalvia.jpg"},
]

MACARENA_FULL_DESC = (
    "Bolso MACARENA de Lúa tejido a mano en crochet de relieve. Silueta redondeada, "
    "asa trenzada con argollas doradas y lazada frontal con terminales metálicos.\n"
    "Disponible en Negro, Crema y Verde salvia (y otros tonos bajo pedido).\n"
    "Elaboración: 100% hecho a mano en Cali, Colombia.\n"
    "Envíos gratis desde $350.000 a toda Colombia y envíos especiales a Estados Unidos y Panamá."
)

MILA_GALLERY = [
    {"color": "Mocca", "image": "/images/products/mila/mocca.jpg"},
    {"color": "Plata", "image": "/images/products/mila/plata.jpg"},
]

MILA_FULL_DESC = (
    "MILÁ by Lúa — Suit\n"
    "Bolso tejido a mano en Cali, Colombia. Disponible en Mocca y Plata.\n"
    "Envíos gratis desde $350.000 a toda Colombia y envíos especiales a Estados Unidos y Panamá."
)

PRODUCTS = [
    {
        "code": "antia-shine-trapillo-metalizado",
        "name": "ANTÍA SHINE",
        "price": 230000,
        "tag": "SHINE",
        "stock": "6 piezas disponibles",
        "colors": ["Plomo", "Plata", "Bronce", "Dorado", "Negro", "Palo de rosa"],
        "desc": "Un diseño que ilumina cualquier look. Bolso tejido a mano en trapillo metalizado, brillo y elegancia en una sola pieza.",
        "full_desc": ANTIA_SHINE_FULL_DESC,
        "image": "/images/products/antia_shine/antiaplomo.jpg",
        "gallery": ANTIA_SHINE_GALLERY,
        "material": "Trapillo metalizado",
    },
    {
        "code": "antia-crochet-algodon",
        "name": "ANTÍA",
        "price": 195000,
        "tag": "Algodón",
        "stock": "5 tonos disponibles",
        "colors": ["Burdeos", "Negro", "Negro y gris", "Terracota y chocolate", "Vainilla"],
        "desc": "Bolso tejido a mano en crochet con detalles únicos. Tú eliges los colores, Lúa lo teje para ti.",
        "full_desc": ANTIA_FULL_DESC,
        "image": "/images/products/antia/burdeos.jpg",
        "gallery": ANTIA_GALLERY,
        "material": "Algodón",
    },
    {
        "code": "bolso-macarena-crochet-relieve",
        "name": "MACARENA",
        "price": 185000,
        "tag": "Asimétrico",
        "stock": "3 tonos disponibles · Otros bajo pedido",
        "colors": ["Negro", "Crema", "Verde salvia", "Otro tono bajo pedido"],
        "desc": "Bolso MACARENA de Lúa tejido a mano en crochet de relieve. Silueta redondeada, asa trenzada con argollas doradas y lazada frontal con terminales metálicos.",
        "full_desc": MACARENA_FULL_DESC,
        "image": "/images/products/macarena/negro.jpg",
        "gallery": MACARENA_GALLERY,
        "material": "Crochet de relieve",
    },
    {
        "code": "mila-suit-tejido-artesanal",
        "name": "MILÁ",
        "price": 185000,
        "tag": "Suit",
        "stock": "2 tonos disponibles",
        "colors": ["Mocca", "Plata"],
        "desc": "Suit. Bolso MILÁ de Lúa tejido a mano en Cali con textura artesanal.",
        "full_desc": MILA_FULL_DESC,
        "image": "/images/products/mila/mocca.jpg",
        "gallery": MILA_GALLERY,
        "material": "Tejido artesanal",
    },
    {"code": "bucket-selene-lurex-lavanda", "name": "SELENE", "price": 225000, "tag": "Noche", "stock": "2 piezas en lote", "colors": ["Lavender", "Rose Gold", "Pearl"], "desc": "Bucket bag. Trapillo con lurex de alta reflexión. La luna en cada puntada.", "image": "/images/products/bucket-selene-lurex-lavanda-01.jpg", "material": "Trapillo con lurex"},
    {"code": "bandolera-cassia-cordon-beige", "name": "CASSIA", "price": 195000, "tag": "Versátil", "stock": "Bajo pedido · 5 días", "colors": ["Sand", "Midnight", "Cognac"], "desc": "Bandolera. Cordón trenzado de alta densidad. Flecos frontales dinámicos.", "image": "/images/products/bandolera-cassia-cordon-beige-01.jpg", "material": "Cordón trenzado"},
    {"code": "bucket-gaia-trapillo-oliva", "name": "GAIA", "price": 210000, "tag": "Asimétrico", "stock": "2 piezas en lote", "colors": ["Olive", "Chocolate", "Noir"], "desc": "Bucket bag. Correa asimétrica: eslabones + banda ancha. Homenaje a la tierra.", "image": "/images/products/bucket-gaia-trapillo-oliva-01.jpg", "material": "Trapillo premium"},
    {"code": "hobo-terra-trapillo-camel", "name": "TERRA", "price": 185000, "tag": "Natural", "stock": "Bajo pedido · 5 días", "colors": ["Camel", "Cream", "Sage"], "desc": "Hobo bag. Anillas metálicas doradas. Tierra colombiana en cada fibra.", "image": "/images/products/hobo-terra-trapillo-camel-01.jpg", "material": "Trapillo premium"},
    {"code": "medialuna-luna-trapillo-blanco", "name": "LUNA", "price": 175000, "tag": "Atemporal", "stock": "3 piezas en lote", "colors": ["White", "Soft Black", "Nude"], "desc": "Media luna. Punto burbuja tridimensional. Medallón dorado como sello.", "image": "/images/products/medialuna-luna-trapillo-blanco-01.jpg", "material": "Trapillo premium"},
    {"code": "mini-flora-trapillo-degradado", "name": "FLORA", "price": 170000, "tag": "Única", "stock": "1 pieza disponible", "colors": ["Sunset", "Forest", "Ocean"], "desc": "Mini tote. Degradado ombré: beige → dorado → marrón. Atardecer colombiano.", "image": "/images/products/mini-flora-trapillo-degradado-01.jpg", "material": "Trapillo degradado"},
    {"code": "bucket-vega-cordon-negro", "name": "VEGA", "price": 180000, "tag": "Urbano", "stock": "Bajo pedido · 5 días", "colors": ["Midnight", "Coffee", "Navy"], "desc": "Bucket bag. Cordón trenzado. Terminaciones metálicas cuadradas.", "image": "/images/products/bucket-vega-cordon-negro-01.jpg", "material": "Cordón trenzado"},
    {"code": "hobo-nova-cintas-crema", "name": "NOVA", "price": 190000, "tag": "Aterciopelado", "stock": "2 piezas en lote", "colors": ["Cloud", "Matcha", "Onyx"], "desc": "Hobo bag. Textura acolchada. Cierre drawstring con cuentas doradas.", "image": "/images/products/hobo-nova-cintas-crema-01.jpg", "material": "Cintas aterciopeladas"},
    {"code": "mini-bucket-sol-lurex-dorado", "name": "SOL", "price": 165000, "tag": "Brillo", "stock": "2 piezas en lote", "colors": ["Golden", "Silver", "Bronze"], "desc": "Mini bucket. Lurex de alta reflexión. La hora dorada en miniatura.", "image": "/images/products/mini-bucket-sol-lurex-dorado-01.jpg", "material": "Lurex"},
    {"code": "mini-nyx-lurex-bronce", "name": "NYX", "price": 175000, "tag": "Nocturna", "stock": "1 pieza disponible", "colors": ["Bronze/Silver", "Gold/Black"], "desc": "Mini bolso. Punto puff bicolor. Gran borla dorada. Alta costura.", "image": "/images/products/mini-nyx-lurex-bronce-01.jpg", "material": "Lurex"},
]

LEGACY_CODE_REDIRECTS = {
    "bucket-elara-trapillo-rosa": "antia-shine-trapillo-metalizado",
    "hobo-aurora-cintas-vino": "antia-crochet-algodon",
    "hobo-freya-cordon-beige": "bolso-macarena-crochet-relieve",
}


def format_price(n: int) -> str:
    return f"${n:,}".replace(",", ".")


# ═══════════════════════════════════════════
# MODELOS DE VALIDACIÓN
# ═══════════════════════════════════════════

BANNED_EMAIL_DOMAINS = {
    "tempmail.com",
    "throwaway.email",
    "guerrillamail.com",
    "mailinator.com",
    "yopmail.com",
}


class LeadModel(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=100)
    email: str = Field(..., min_length=5, max_length=100)
    telefono: str = Field(..., min_length=7, max_length=25)
    mensaje: str = Field(..., min_length=10, max_length=2000)
    honeypot: str = ""
    math_answer: str = ""

    @validator("nombre")
    def sanitize_nombre(cls, v: str) -> str:
        v = escape(v.strip())
        if not re.match(r"^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s\.\-]+$", v):
            raise ValueError("Nombre inválido")
        return v

    @validator("email")
    def validate_email(cls, v: str) -> str:
        v = v.strip().lower()
        if not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", v):
            raise ValueError("Email inválido")
        if v.split("@")[-1] in BANNED_EMAIL_DOMAINS:
            raise ValueError("Email no válido")
        return v

    @validator("telefono")
    def validate_telefono(cls, v: str) -> str:
        cleaned = v.strip()
        if not re.match(r"^\+?[0-9\s\-\(\)]{7,25}$", cleaned):
            raise ValueError("Teléfono inválido")
        return cleaned

    @validator("mensaje")
    def sanitize_mensaje(cls, v: str) -> str:
        return escape(v.strip())


class SubscribeModel(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=100)
    email: str = Field(..., min_length=5, max_length=100)
    telefono: Optional[str] = Field("", max_length=25)
    honeypot: str = ""
    math_answer: str = ""

    @validator("nombre")
    def sanitize_nombre(cls, v: str) -> str:
        v = escape(v.strip())
        if not re.match(r"^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s\.\-]+$", v):
            raise ValueError("Nombre inválido")
        return v

    @validator("email")
    def validate_email(cls, v: str) -> str:
        v = v.strip().lower()
        if not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", v):
            raise ValueError("Email inválido")
        if v.split("@")[-1] in BANNED_EMAIL_DOMAINS:
            raise ValueError("Email no válido")
        return v

    @validator("telefono")
    def validate_telefono(cls, v: Optional[str]) -> str:
        cleaned = (v or "").strip()
        if not cleaned:
            return ""
        if not re.match(r"^\+?[0-9\s\-\(\)]{7,25}$", cleaned):
            raise ValueError("Teléfono inválido")
        return cleaned


# ═══════════════════════════════════════════
# RATE LIMITING (en memoria, sin loop infinito)
# ═══════════════════════════════════════════

class RateLimiter:
    def __init__(self):
        self.store: Dict[str, List[float]] = {}
        self.blocked: Dict[str, float] = {}
        self._last_cleanup: float = time.time()

    def _maybe_cleanup(self, now: float):
        if now - self._last_cleanup < 600:
            return
        self._last_cleanup = now
        self.store = {
            ip: [t for t in times if now - t < 3600]
            for ip, times in self.store.items()
        }
        self.store = {ip: times for ip, times in self.store.items() if times}
        self.blocked = {ip: until for ip, until in self.blocked.items() if now < until}

    def is_allowed(self, ip: str, max_requests: int = 5, window_seconds: int = 60) -> bool:
        now = time.time()
        self._maybe_cleanup(now)

        if ip in self.blocked:
            if now < self.blocked[ip]:
                return False
            del self.blocked[ip]

        timestamps = [t for t in self.store.get(ip, []) if now - t < window_seconds]
        if len(timestamps) >= max_requests:
            self.blocked[ip] = now + 300
            self.store[ip] = timestamps
            return False

        timestamps.append(now)
        self.store[ip] = timestamps
        return True


rate_limiter = RateLimiter()

# ═══════════════════════════════════════════
# SECURITY HEADERS & CORS
# ═══════════════════════════════════════════

@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline'; "
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://fonts.gstatic.com; "
        "font-src 'self' https://fonts.gstatic.com; "
        "img-src 'self' data: https:; "
        "connect-src 'self' https://wa.me;"
    )
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    return response


app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "X-API-Key"],
)

# ═══════════════════════════════════════════
# RUTAS DE API, SEO Y GEO
# ═══════════════════════════════════════════

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}


@app.get("/api/products")
async def get_products():
    return {"products": PRODUCTS}


@app.get("/sitemap.xml")
async def serve_sitemap():
    today = datetime.utcnow().strftime("%Y-%m-%d")
    urls = []

    for page in SITE_PAGES:
        urls.append(
            f"  <url>\n"
            f"    <loc>{SITE_URL}{page['path']}</loc>\n"
            f"    <lastmod>{today}</lastmod>\n"
            f"    <changefreq>{page['changefreq']}</changefreq>\n"
            f"    <priority>{page['priority']}</priority>\n"
            f"  </url>"
        )

    for p in PRODUCTS:
        urls.append(
            f"  <url>\n"
            f"    <loc>{SITE_URL}/p/{p['code']}</loc>\n"
            f"    <lastmod>{today}</lastmod>\n"
            f"    <changefreq>monthly</changefreq>\n"
            f"    <priority>0.8</priority>\n"
            f"  </url>"
        )

    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>"
    )
    return Response(content=xml, media_type="application/xml")


@app.get("/robots.txt", response_class=Response)
async def serve_robots():
    content = (
        "User-agent: *\n"
        "Allow: /\n"
        "Allow: /p/\n"
        "Disallow: /api/\n\n"
        "# Permitir explícitamente rastreo para motores de IA (GEO)\n"
        "User-agent: GPTBot\n"
        "Allow: /\n\n"
        "User-agent: OAI-SearchBot\n"
        "Allow: /\n\n"
        "User-agent: ClaudeBot\n"
        "Allow: /\n\n"
        "User-agent: PerplexityBot\n"
        "Allow: /\n\n"
        "User-agent: Google-Extended\n"
        "Allow: /\n\n"
        f"Sitemap: {SITE_URL}/sitemap.xml\n"
    )
    return Response(content=content, media_type="text/plain; charset=utf-8")


@app.get("/llms.txt", response_class=Response)
async def serve_llms_txt():
    lines = [
        "# Lúa Design (Lúa Atelier) — Colección 2027",
        "",
        "> Atelier de bolsos de alta costura tejidos 100% a mano en Cali, Colombia. "
        "Fundado por Martha García. Piezas artesanales en trapillo metalizado, algodón, "
        "crochet de relieve, cordón trenzado, cintas aterciopeladas y lurex.",
        "",
        "## Información clave",
        f"- Sitio web: {SITE_URL}/",
        "- Ubicación: Cali, Valle del Cauca, Colombia (envíos gratis desde $350.000 COP a toda Colombia; envíos especiales a Estados Unidos y Panamá)",
        "- Fundadora: Martha García",
        "- Rango de precios: $165.000 - $230.000 COP",
        "- Contacto / WhatsApp: +57 316 833 1986",
        "- Instagram: https://www.instagram.com/lua.design.col/",
        "- Correo: marthaisagq@gmail.com",
        "- Cuidado: limpieza suave a mano con paño húmedo y jabón neutro; secado a la sombra.",
        "",
        "## Colección",
    ]
    for p in PRODUCTS:
        price_fmt = format_price(p["price"])
        material = p.get("material", "Tejido artesanal")
        colors_str = ", ".join(p.get("colors", []))
        lines.append(
            f"- [{p['name']}]({SITE_URL}/p/{p['code']}): {p['desc']} "
            f"Colores: {colors_str}. Stock: {p.get('stock', 'Bajo pedido')}. "
            f"Material: {material}. Precio: {price_fmt} COP."
        )
    lines.append("")
    lines.append(f"## Sitemap\n- {SITE_URL}/sitemap.xml")
    return Response(content="\n".join(lines), media_type="text/plain; charset=utf-8")


@app.get("/p/{product_code}", response_class=HTMLResponse)
async def serve_product_page(product_code: str):
    resolved_code = LEGACY_CODE_REDIRECTS.get(product_code, product_code)
    product = next((p for p in PRODUCTS if p["code"] == resolved_code), None)
    if not product:
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    name = escape(product["name"])
    desc = escape(product["desc"])
    full_desc = escape(product.get("full_desc", product["desc"]))
    tag = escape(product["tag"])
    stock = escape(product.get("stock", "Bajo pedido · 5 días"))
    material = escape(product.get("material", "Tejido artesanal"))
    colors = product.get("colors", ["Natural"])
    price_num = product["price"]
    price_fmt = format_price(price_num)
    canonical = f"{SITE_URL}/p/{product['code']}"

    gallery = product.get("gallery") or [
        {"color": colors[0], "image": product["image"]}
    ]
    image_urls_json = json.dumps(
        [{"color": g["color"], "src": g["image"]} for g in gallery],
        ensure_ascii=False,
    )
    schema_images_json = json.dumps(
        [f"{SITE_URL}{g['image']}" for g in gallery],
        ensure_ascii=False,
    )
    primary_image_url = f"{SITE_URL}{gallery[0]['image']}"

    color_options_html = "\n".join(
        f'          <option value="{escape(c)}">{escape(c)}</option>' for c in colors
    )
    product_json = json.dumps(
        {
            "code": product["code"],
            "name": product["name"],
            "price": product["price"],
            "colors": colors,
            "fullDesc": product.get("full_desc", product["desc"]),
        },
        ensure_ascii=False,
    )

    wa_text = (
        f"Hola Lúa, me interesa el bolso {product['name']} "
        f"({price_fmt} COP) de Lúa Design.\n{canonical}"
    )
    wa_url = f"https://wa.me/{WHATSAPP_NUMBER}?text={urllib.parse.quote(wa_text)}"
    consult_wa_text = (
        f"Hola LÚA, quiero consultar dudas sobre {product['name']} "
        f"({price_fmt} COP).\n{canonical}"
    )
    consult_wa_url = f"https://wa.me/{WHATSAPP_NUMBER}?text={urllib.parse.quote(consult_wa_text)}"

    carousel_slides_html = "\n".join(
        f'          <div class="slide" data-index="{idx}" data-color="{escape(g["color"])}">'
        f'<img src="{escape(g["image"])}" alt="Bolso {name} en tono {escape(g["color"])} tejido a mano en Cali">'
        f'<span class="slide-badge">{escape(g["color"])}</span></div>'
        for idx, g in enumerate(gallery)
    )
    dots_html = "\n".join(
        f'          <button type="button" class="dot{" active" if idx == 0 else ""}" data-index="{idx}" aria-label="Ver tono {escape(g["color"])}"></button>'
        for idx, g in enumerate(gallery)
    )

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{name} | Bolso de Crochet Hecho a Mano en Cali | Lúa Design 2027</title>
<meta name="description" content="{desc} Hecho a mano en Cali, Colombia. Precio: {price_fmt} COP. Envíos gratis desde $350.000 COP.">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="product">
<meta property="og:title" content="{name} — Lúa Design">
<meta property="og:description" content="{desc} Precio: {price_fmt} COP">
<meta property="og:image" content="{primary_image_url}">
<meta property="og:url" content="{canonical}">
<meta property="og:locale" content="es_CO">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{name} — Lúa Design">
<meta name="twitter:description" content="{desc} Precio: {price_fmt} COP">
<meta name="twitter:image" content="{primary_image_url}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@300;400;600&family=Inter:wght@300;400;500;600&display=swap" rel="stylesheet">
<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": "{name}",
  "description": "{desc}",
  "image": {schema_images_json},
  "sku": "{product['code']}",
  "material": "{material}",
  "brand": {{
    "@type": "Brand",
    "name": "Lúa Design"
  }},
  "offers": {{
    "@type": "Offer",
    "url": "{canonical}",
    "priceCurrency": "COP",
    "price": "{price_num}",
    "availability": "https://schema.org/MadeToOrder",
    "itemCondition": "https://schema.org/NewCondition"
  }}
}}
</script>
<style>
  *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ background: #FAFAF7; color: #0A0A0A; font-family: 'Inter', sans-serif; line-height: 1.6; }}
  button, select {{ font-family: inherit; cursor: pointer; }}
  a {{ text-decoration: none; color: inherit; }}

  .nav-glass {{
    position: sticky; top: 0; z-index: 50;
    background: rgba(255,255,255,0.94); backdrop-filter: blur(20px);
    border-bottom: 1px solid rgba(10,10,10,0.08);
  }}
  .nav-inner {{ max-width: 80rem; margin: 0 auto; padding: 0 1.5rem; height: 5rem; display: flex; align-items: center; justify-content: space-between; }}
  .nav-logo-link {{ display: flex; align-items: center; gap: 0.9rem; }}
  .nav-logo-link img {{ height: 3.5rem; width: auto; }}
  .nav-logo-text {{ font-family: 'Cormorant Garamond', serif; font-size: 2rem; letter-spacing: 0.1em; color: #0A0A0A; }}
  .nav-desktop {{ display: none; align-items: center; gap: 2rem; font-size: 0.72rem; letter-spacing: 0.2em; text-transform: uppercase; color: #0A0A0A; }}
  .nav-desktop a:hover {{ color: #B8935A; }}
  @media (min-width: 768px) {{ .nav-desktop {{ display: flex; }} }}
  .nav-actions {{ display: flex; align-items: center; gap: 1rem; }}
  .cart-link {{ position: relative; display: inline-flex; align-items: center; gap: 0.45rem; font-size: 0.72rem; letter-spacing: 0.2em; text-transform: uppercase; color: #0A0A0A; }}
  .cart-badge {{ background: #0A0A0A; color: #FFFFFF; font-size: 10px; width: 1.25rem; height: 1.25rem; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; font-weight: 600; }}

  .wrap {{ max-width: 1080px; margin: 2.5rem auto; padding: 0 1.5rem; display: grid; grid-template-columns: 1fr; gap: 2.5rem; }}
  @media (min-width: 860px) {{ .wrap {{ grid-template-columns: 1.05fr 0.95fr; align-items: start; }} }}

  .carousel-shell {{ position: relative; background: #FFFFFF; border: 1px solid #E8E5DF; border-radius: 2px; overflow: hidden; box-shadow: 0 20px 50px rgba(10,10,10,0.06); }}
  .slides-track {{ display: flex; overflow-x: auto; scroll-snap-type: x mandatory; scroll-behavior: smooth; scrollbar-width: none; -webkit-overflow-scrolling: touch; }}
  .slides-track::-webkit-scrollbar {{ display: none; }}
  .slide {{ flex: 0 0 100%; scroll-snap-align: start; position: relative; aspect-ratio: 1 / 1; cursor: zoom-in; background: #FAFAF7; display: flex; align-items: center; justify-content: center; }}
  .slide img {{ width: 100%; height: 100%; object-fit: contain; padding: 0.5rem; display: block; }}
  .slide-badge {{ position: absolute; bottom: 0.9rem; left: 0.9rem; background: rgba(255,255,255,0.92); color: #0A0A0A; font-size: 0.68rem; letter-spacing: 0.2em; text-transform: uppercase; padding: 0.35rem 0.75rem; border: 1px solid #E8E5DF; }}
  .dots {{ display: flex; justify-content: center; gap: 0.5rem; padding: 0.9rem 1rem; background: #FFFFFF; border-top: 1px solid #F0EDE6; }}
  .dot {{ width: 8px; height: 8px; border-radius: 50%; border: none; background: #DCD7CE; transition: all 0.25s ease; }}
  .dot.active {{ width: 22px; border-radius: 999px; background: #B8935A; }}
  .zoom-hint {{ text-align: center; font-size: 0.7rem; letter-spacing: 0.16em; text-transform: uppercase; color: #777777; padding-bottom: 0.85rem; background: #FFFFFF; }}

  .tag {{ font-size: 10px; letter-spacing: 0.35em; text-transform: uppercase; color: #B8935A; margin-bottom: 0.65rem; display: inline-block; }}
  h1 {{ font-family: 'Cormorant Garamond', serif; font-size: 3rem; font-weight: 400; line-height: 1.08; margin-bottom: 0.5rem; }}
  .price {{ font-family: 'Cormorant Garamond', serif; font-size: 2rem; color: #0A0A0A; margin-bottom: 0.85rem; }}
  .desc {{ color: #444444; font-size: 0.92rem; white-space: pre-line; margin-bottom: 1rem; }}
  .stock {{ font-size: 0.72rem; letter-spacing: 0.2em; text-transform: uppercase; color: #8A6A3B; margin-bottom: 1.25rem; }}
  .label {{ display: block; font-size: 10px; letter-spacing: 0.28em; text-transform: uppercase; color: #555555; margin-bottom: 0.4rem; }}
  .select {{ width: 100%; padding: 0.8rem 0.95rem; border: 1px solid #DCD7CE; background: #FFFFFF; font-size: 0.8rem; letter-spacing: 0.1em; text-transform: uppercase; margin-bottom: 1.1rem; outline: none; }}
  .methods {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.5rem; margin-bottom: 1.2rem; }}
  .method-btn {{ border: 1px solid #DCD7CE; background: #FFFFFF; padding: 0.65rem 0.35rem; font-size: 0.68rem; letter-spacing: 0.14em; text-transform: uppercase; color: #555555; }}
  .method-btn.active {{ background: #0A0A0A; color: #FFFFFF; border-color: #0A0A0A; font-weight: 600; }}
  .btn {{ display: block; background: #0A0A0A; color: #FFFFFF; border: 1px solid #0A0A0A; padding: 1rem 2rem; font-size: 0.75rem; letter-spacing: 0.25em; text-transform: uppercase; font-weight: 600; width: 100%; margin-bottom: 0.7rem; transition: background 0.3s ease; }}
  .btn:hover {{ background: #B8935A; border-color: #B8935A; }}
  .btn-outline {{ display: block; background: #FFFFFF; color: #0A0A0A; border: 1px solid #0A0A0A; padding: 0.9rem 1.5rem; font-size: 0.72rem; letter-spacing: 0.22em; text-transform: uppercase; font-weight: 500; width: 100%; }}
  .meta {{ border-top: 1px solid #E8E5DF; border-bottom: 1px solid #E8E5DF; padding: 1rem 0; margin: 1.4rem 0; font-size: 0.84rem; color: #555555; }}
  .meta p {{ margin-bottom: 0.35rem; }}
  .meta strong {{ color: #0A0A0A; font-weight: 500; }}

  .cta-lua-shine {{
    display: inline-flex; align-items: center; justify-content: center; width: 100%;
    padding: 0.95rem 1.25rem; margin-top: 0.35rem; border-radius: 2px;
    font-family: 'Cormorant Garamond', serif; font-size: 1.28rem; font-weight: 600; letter-spacing: 0.08em;
    color: #5C4014; border: 1px solid #D4AF6A;
    background: linear-gradient(110deg, #FBF6EC 0%, #F3E4C2 38%, #FFFDF8 50%, #E8CFA0 62%, #FBF6EC 100%);
    background-size: 240% 100%;
    animation: luaGoldSweep 3.4s ease-in-out infinite;
    box-shadow: 0 8px 24px rgba(184, 147, 90, 0.18);
  }}
  @keyframes luaGoldSweep {{
    0% {{ background-position: 100% 50%; }}
    55% {{ background-position: 0% 50%; }}
    100% {{ background-position: 100% 50%; }}
  }}
  .secondary {{ display: block; text-align: center; margin-top: 0.9rem; font-size: 0.72rem; letter-spacing: 0.16em; text-transform: uppercase; color: #555555; }}

  .lb-modal {{ position: fixed; inset: 0; z-index: 200; background: rgba(10,10,10,0.92); display: none; align-items: center; justify-content: center; padding: 1.5rem; overflow-y: auto; }}
  .lb-modal.open {{ display: flex; }}
  .lb-card {{ background: #FFFFFF; max-width: 880px; width: 100%; display: grid; grid-template-columns: 1fr; overflow: hidden; border-radius: 2px; position: relative; }}
  @media (min-width: 768px) {{ .lb-card {{ grid-template-columns: 1.15fr 0.85fr; }} }}
  .lb-close {{ position: absolute; top: 0.75rem; right: 0.75rem; z-index: 10; width: 38px; height: 38px; border-radius: 50%; background: rgba(255,255,255,0.95); color: #0A0A0A; font-size: 1.5rem; border: 1px solid #E8E5DF; }}
  .lb-img-wrap {{ background: #FAFAF7; display: flex; align-items: center; justify-content: center; }}
  .lb-img-wrap img {{ width: 100%; max-height: 75vh; object-fit: contain; }}
  .lb-body {{ padding: 2rem; display: flex; flex-direction: column; justify-content: center; gap: 1rem; }}
  .lb-body h2 {{ font-family: 'Cormorant Garamond', serif; font-size: 2rem; font-weight: 400; }}
  .lb-desc {{ font-size: 0.92rem; color: #444444; white-space: pre-line; }}

  .toast {{ position: fixed; bottom: 24px; left: 50%; transform: translateX(-50%) translateY(16px); background: #0A0A0A; color: #FFFFFF; padding: 0.8rem 1.5rem; border-radius: 999px; font-size: 0.82rem; opacity: 0; pointer-events: none; transition: all 0.3s ease; z-index: 300; }}
  .toast.show {{ opacity: 1; transform: translateX(-50%) translateY(0); }}
</style>
</head>
<body>
  <nav class="nav-glass" role="navigation" aria-label="Navegación principal">
    <div class="nav-inner">
      <a href="/" class="nav-logo-link" aria-label="Lúa Design - Inicio">
        <img src="/images/logo/lua-logo-dark.png" alt="Logo Lúa Design">
        <span class="nav-logo-text">Lúa</span>
      </a>
      <div class="nav-desktop">
        <a href="/#coleccion">Colección</a>
        <a href="/#mujeres">Mujeres Lúa</a>
        <a href="/#historia">Atelier</a>
        <a href="/#materiales">Materiales</a>
        <a href="/#contacto">Contacto</a>
      </div>
      <div class="nav-actions">
        <a href="/#coleccion" class="cart-link">
          <span>Bolsa</span>
          <span id="navCartCount" class="cart-badge">0</span>
        </a>
      </div>
    </div>
  </nav>

  <main class="wrap">
    <div>
      <div class="carousel-shell">
        <div id="slidesTrack" class="slides-track" role="region" aria-label="Galería de colores de {name}">
{carousel_slides_html}
        </div>
        <div id="carouselDots" class="dots" aria-label="Indicadores de color">
{dots_html}
        </div>
        <p class="zoom-hint">Desliza para ver los tonos · Toca para ampliar y leer detalles</p>
      </div>
    </div>

    <div>
      <span class="tag">{tag}</span>
      <h1>{name}</h1>
      <p class="price">{price_fmt} COP</p>
      <p class="desc">{full_desc}</p>
      <p class="stock">{stock}</p>

      <label class="label" for="colorSelect">Elige tu color</label>
      <select id="colorSelect" class="select">
{color_options_html}
      </select>

      <span class="label">Método de pago preferido</span>
      <div class="methods" role="tablist" aria-label="Método de pago">
        <button type="button" class="method-btn active" data-method="WhatsApp">WhatsApp</button>
        <button type="button" class="method-btn" data-method="Nequi">Nequi</button>
        <button type="button" class="method-btn" data-method="Wompi / PSE">Wompi / PSE</button>
      </div>

      <button type="button" id="buyNowBtn" class="btn">Comprar ahora por WhatsApp</button>
      <button type="button" id="addBagBtn" class="btn-outline">Añadir a mi Bolsa</button>

      <div class="meta">
        <p><strong>Material:</strong> {material}</p>
        <p><strong>Elaboración:</strong> 100% hecho a mano en Cali, Colombia</p>
        <p><strong>Envíos:</strong> Gratis desde $350.000 COP a toda Colombia · Envíos especiales a Estados Unidos y Panamá</p>
      </div>

      <a href="{consult_wa_url}" target="_blank" rel="noopener noreferrer" class="cta-lua-shine">
        Consultar dudas directo con LÚA
      </a>
      <a href="/#coleccion" class="secondary">Explorar las 14 piezas de la colección</a>
    </div>
  </main>

  <div id="productLightbox" class="lb-modal" role="dialog" aria-modal="true" aria-label="Vista ampliada del producto">
    <div class="lb-card">
      <button type="button" id="lbClose" class="lb-close" aria-label="Cerrar vista ampliada">×</button>
      <div class="lb-img-wrap">
        <img id="lbImg" src="{primary_image_url}" alt="{name}">
      </div>
      <div class="lb-body">
        <span class="tag" id="lbColorLabel">{colors[0]}</span>
        <h2>{name} — {price_fmt} COP</h2>
        <p class="lb-desc">{full_desc}</p>
        <a href="{wa_url}" target="_blank" rel="noopener noreferrer" class="btn" style="margin-bottom:0;">Pedir este tono por WhatsApp</a>
      </div>
    </div>
  </div>

  <div id="toast" class="toast">Añadido a tu bolsa</div>

  <script>
    const PRODUCT = {product_json};
    const GALLERY = {image_urls_json};
    let selectedMethod = 'WhatsApp';
    let currentSlide = 0;

    const track = document.getElementById('slidesTrack');
    const dots = [...document.querySelectorAll('#carouselDots .dot')];
    const colorSelect = document.getElementById('colorSelect');
    const lb = document.getElementById('productLightbox');
    const lbImg = document.getElementById('lbImg');
    const lbColorLabel = document.getElementById('lbColorLabel');

    function syncCartBadge() {{
      const cart = JSON.parse(localStorage.getItem('lua_cart') || '[]');
      const total = cart.reduce((s, i) => s + (i.qty || 1), 0);
      const badge = document.getElementById('navCartCount');
      if (badge) badge.textContent = total;
    }}
    syncCartBadge();

    function goToSlide(idx) {{
      if (!track || !GALLERY.length) return;
      currentSlide = ((idx % GALLERY.length) + GALLERY.length) % GALLERY.length;
      track.scrollTo({{ left: currentSlide * track.clientWidth, behavior: 'smooth' }});
      dots.forEach((d, i) => d.classList.toggle('active', i === currentSlide));
      const item = GALLERY[currentSlide];
      if (item && colorSelect) {{
        const match = [...colorSelect.options].find(o => o.value.toLowerCase() === item.color.toLowerCase());
        if (match) colorSelect.value = match.value;
      }}
    }}

    dots.forEach(dot => dot.addEventListener('click', () => goToSlide(Number(dot.dataset.index))));
    colorSelect.addEventListener('change', () => {{
      const idx = GALLERY.findIndex(g => g.color.toLowerCase() === colorSelect.value.toLowerCase());
      if (idx >= 0) goToSlide(idx);
    }});

    track.addEventListener('scroll', () => {{
      const idx = Math.round(track.scrollLeft / Math.max(track.clientWidth, 1));
      if (idx !== currentSlide && idx >= 0 && idx < GALLERY.length) {{
        currentSlide = idx;
        dots.forEach((d, i) => d.classList.toggle('active', i === currentSlide));
      }}
    }}, {{ passive: true }});

    document.querySelectorAll('.slide').forEach(slide => {{
      slide.addEventListener('click', () => {{
        const idx = Number(slide.dataset.index || 0);
        const item = GALLERY[idx] || GALLERY[0];
        lbImg.src = item.src;
        lbImg.alt = `${{PRODUCT.name}} en tono ${{item.color}}`;
        lbColorLabel.textContent = `Tono: ${{item.color}}`;
        lb.classList.add('open');
      }});
    }});

    document.getElementById('lbClose').addEventListener('click', () => lb.classList.remove('open'));
    lb.addEventListener('click', e => {{ if (e.target === lb) lb.classList.remove('open'); }});

    document.querySelectorAll('.method-btn').forEach(btn => {{
      btn.addEventListener('click', () => {{
        document.querySelectorAll('.method-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        selectedMethod = btn.dataset.method;
      }});
    }});

    function showToast(msg) {{
      const el = document.getElementById('toast');
      el.textContent = msg;
      el.classList.add('show');
      setTimeout(() => el.classList.remove('show'), 2200);
    }}

    document.getElementById('addBagBtn').addEventListener('click', () => {{
      const color = colorSelect.value;
      const cart = JSON.parse(localStorage.getItem('lua_cart') || '[]');
      const existing = cart.find(i => i.code === PRODUCT.code && i.color === color);
      if (existing) existing.qty++;
      else cart.push({{ code: PRODUCT.code, color, qty: 1 }});
      localStorage.setItem('lua_cart', JSON.stringify(cart));
      syncCartBadge();
      showToast(`${{PRODUCT.name}} (${{color}}) añadido a tu bolsa`);
    }});

    document.getElementById('buyNowBtn').addEventListener('click', () => {{
      const color = colorSelect.value;
      const priceFmt = '$' + PRODUCT.price.toLocaleString('es-CO');
      const msg =
        `Hola LÚA, quiero comprar esta pieza en Lúa Design:\\n\\n` +
        `*Pieza:* ${{PRODUCT.name}}\\n` +
        `*Color:* ${{color}}\\n` +
        `*Precio:* ${{priceFmt}} COP\\n` +
        `*Método de pago:* ${{selectedMethod}}\\n` +
        `*Link:* ${{window.location.href}}`;
      window.open(`https://wa.me/{WHATSAPP_NUMBER}?text=${{encodeURIComponent(msg)}}`, '_blank', 'noopener,noreferrer');
    }});
  </script>
</body>
</html>"""
    return HTMLResponse(content=html)


@app.post("/api/leads")
async def create_lead(lead: LeadModel, request: Request):
    verify_api_key(request)
    client_ip = get_client_ip(request)
    if not rate_limiter.is_allowed(client_ip, max_requests=5, window_seconds=60):
        raise HTTPException(status_code=429, detail="Demasiadas peticiones. Intenta en unos minutos.")
    if lead.honeypot:
        raise HTTPException(status_code=400, detail="Error de validación.")
    if lead.math_answer != "7":
        raise HTTPException(status_code=400, detail="Respuesta de seguridad incorrecta.")
    logger.info(f"Lead recibido: {lead.nombre} | {lead.email} | {lead.telefono} | {client_ip}")
    return {"status": "success", "message": "Mensaje recibido. Te contactaremos pronto."}


@app.post("/api/subscribe")
async def subscribe_newsletter(subscribe: SubscribeModel, request: Request):
    verify_api_key(request)
    client_ip = get_client_ip(request)
    if not rate_limiter.is_allowed(client_ip, max_requests=3, window_seconds=60):
        raise HTTPException(status_code=429, detail="Demasiadas peticiones. Intenta en unos minutos.")
    if subscribe.honeypot:
        raise HTTPException(status_code=400, detail="Error de validación.")
    if subscribe.math_answer != "7":
        raise HTTPException(status_code=400, detail="Respuesta de seguridad incorrecta.")
    logger.info(
        f"Suscripción recibida: {subscribe.nombre} | {subscribe.email} | "
        f"{subscribe.telefono or 'sin teléfono'} | {client_ip}"
    )
    return {
        "status": "success",
        "message": "¡Bienvenida al círculo de Lúa Design! Pronto recibirás nuestras nuevas colecciones.",
    }