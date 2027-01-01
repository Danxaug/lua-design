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
    version="2.2.0",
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

PRODUCTS = [
    {"code": "bucket-elara-trapillo-rosa", "name": "Élara", "price": 215000, "tag": "Best Seller", "stock": "2 piezas en lote", "colors": ["Dusty Rose", "Crème", "Cappuccino"], "desc": "Bucket bag. Trapillo premium. Correa de eslabones ovalados tejidos individualmente.", "image": "/images/products/bucket-elara-trapillo-rosa-01.jpg", "material": "Trapillo premium"},
    {"code": "hobo-freya-cordon-beige", "name": "Freya", "price": 235000, "tag": "Statement", "stock": "1 pieza disponible", "colors": ["Natural Sand", "Terracotta", "Olive"], "desc": "Hobo bag. Macramé ancestral + crochet contemporáneo. +12 horas de trabajo.", "image": "/images/products/hobo-freya-cordon-beige-01.jpg", "material": "Cordón y macramé"},
    {"code": "bucket-selene-lurex-lavanda", "name": "Selene", "price": 225000, "tag": "Noche", "stock": "2 piezas en lote", "colors": ["Lavender", "Rose Gold", "Pearl"], "desc": "Bucket bag. Trapillo con lurex de alta reflexión. La luna en cada puntada.", "image": "/images/products/bucket-selene-lurex-lavanda-01.jpg", "material": "Trapillo con lurex"},
    {"code": "bandolera-cassia-cordon-beige", "name": "Cassia", "price": 195000, "tag": "Versátil", "stock": "Bajo pedido · 5 días", "colors": ["Sand", "Midnight", "Cognac"], "desc": "Bandolera. Cordón trenzado de alta densidad. Flecos frontales dinámicos.", "image": "/images/products/bandolera-cassia-cordon-beige-01.jpg", "material": "Cordón trenzado"},
    {"code": "bucket-gaia-trapillo-oliva", "name": "Gaia", "price": 210000, "tag": "Asimétrico", "stock": "2 piezas en lote", "colors": ["Olive", "Chocolate", "Noir"], "desc": "Bucket bag. Correa asimétrica: eslabones + banda ancha. Homenaje a la tierra.", "image": "/images/products/bucket-gaia-trapillo-oliva-01.jpg", "material": "Trapillo premium"},
    {"code": "hobo-aurora-cintas-vino", "name": "Aurora", "price": 220000, "tag": "Autor", "stock": "1 pieza disponible", "colors": ["Burgundy", "Noir Pearl", "Cognac"], "desc": "Hobo bag. Cintas de trapillo premium. Flecos con perlas doradas.", "image": "/images/products/hobo-aurora-cintas-vino-01.jpg", "material": "Cintas de trapillo"},
    {"code": "hobo-terra-trapillo-camel", "name": "Terra", "price": 185000, "tag": "Natural", "stock": "Bajo pedido · 5 días", "colors": ["Camel", "Cream", "Sage"], "desc": "Hobo bag. Anillas metálicas doradas. Tierra colombiana en cada fibra.", "image": "/images/products/hobo-terra-trapillo-camel-01.jpg", "material": "Trapillo premium"},
    {"code": "medialuna-luna-trapillo-blanco", "name": "Luna", "price": 175000, "tag": "Atemporal", "stock": "3 piezas en lote", "colors": ["White", "Soft Black", "Nude"], "desc": "Media luna. Punto burbuja tridimensional. Medallón dorado como sello.", "image": "/images/products/medialuna-luna-trapillo-blanco-01.jpg", "material": "Trapillo premium"},
    {"code": "mini-flora-trapillo-degradado", "name": "Flora", "price": 170000, "tag": "Única", "stock": "1 pieza disponible", "colors": ["Sunset", "Forest", "Ocean"], "desc": "Mini tote. Degradado ombré: beige → dorado → marrón. Atardecer colombiano.", "image": "/images/products/mini-flora-trapillo-degradado-01.jpg", "material": "Trapillo degradado"},
    {"code": "bucket-vega-cordon-negro", "name": "Vega", "price": 180000, "tag": "Urbano", "stock": "Bajo pedido · 5 días", "colors": ["Midnight", "Coffee", "Navy"], "desc": "Bucket bag. Cordón trenzado. Terminaciones metálicas cuadradas.", "image": "/images/products/bucket-vega-cordon-negro-01.jpg", "material": "Cordón trenzado"},
    {"code": "hobo-nova-cintas-crema", "name": "Nova", "price": 190000, "tag": "Aterciopelado", "stock": "2 piezas en lote", "colors": ["Cloud", "Matcha", "Onyx"], "desc": "Hobo bag. Textura acolchada. Cierre drawstring con cuentas doradas.", "image": "/images/products/hobo-nova-cintas-crema-01.jpg", "material": "Cintas aterciopeladas"},
    {"code": "mini-bucket-sol-lurex-dorado", "name": "Sol", "price": 165000, "tag": "Brillo", "stock": "2 piezas en lote", "colors": ["Golden", "Silver", "Bronze"], "desc": "Mini bucket. Lurex de alta reflexión. La hora dorada en miniatura.", "image": "/images/products/mini-bucket-sol-lurex-dorado-01.jpg", "material": "Lurex"},
    {"code": "mini-nyx-lurex-bronce", "name": "Nyx", "price": 175000, "tag": "Nocturna", "stock": "1 pieza disponible", "colors": ["Bronze/Silver", "Gold/Black"], "desc": "Mini bolso. Punto puff bicolor. Gran borla dorada. Alta costura.", "image": "/images/products/mini-nyx-lurex-bronce-01.jpg", "material": "Lurex"},
]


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
        "# Lúa Design (Lúa Atelier)",
        "",
        "> Atelier de bolsos de alta costura tejidos 100% a mano en Cali, Colombia. "
        "Fundado por Martha García. Piezas artesanales en trapillo premium, cordón trenzado, "
        "cintas aterciopeladas, macramé y lurex.",
        "",
        "## Información clave",
        f"- Sitio web: {SITE_URL}/",
        "- Ubicación: Cali, Valle del Cauca, Colombia (envíos nacionales)",
        "- Fundadora: Martha García",
        "- Rango de precios: $165.000 - $235.000 COP (envío gratis desde $300.000 COP)",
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
        lines.append(
            f"- [{p['name']}]({SITE_URL}/p/{p['code']}): {p['desc']} "
            f"Material: {material}. Precio: {price_fmt} COP."
        )
    lines.append("")
    lines.append(f"## Sitemap\n- {SITE_URL}/sitemap.xml")
    return Response(content="\n".join(lines), media_type="text/plain; charset=utf-8")


@app.get("/p/{product_code}", response_class=HTMLResponse)
async def serve_product_page(product_code: str):
    product = next((p for p in PRODUCTS if p["code"] == product_code), None)
    if not product:
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    name = escape(product["name"])
    desc = escape(product["desc"])
    tag = escape(product["tag"])
    stock = escape(product.get("stock", "Bajo pedido · 5 días"))
    material = escape(product.get("material", "Tejido artesanal"))
    colors = product.get("colors", ["Natural"])
    price_num = product["price"]
    price_fmt = format_price(price_num)
    canonical = f"{SITE_URL}/p/{product_code}"
    image_url = f"{SITE_URL}{product['image']}"

    color_options_html = "\n".join(
        f'          <option value="{escape(c)}">{escape(c)}</option>' for c in colors
    )
    product_json = json.dumps(
        {
            "code": product["code"],
            "name": product["name"],
            "price": product["price"],
            "colors": colors,
        },
        ensure_ascii=False,
    )

    wa_text = (
        f"Hola Martha, me interesa el bolso {product['name']} "
        f"({price_fmt} COP) de Lúa Design.\n{canonical}"
    )
    wa_url = f"https://wa.me/{WHATSAPP_NUMBER}?text={urllib.parse.quote(wa_text)}"

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{name} | Bolso de Crochet Hecho a Mano en Cali | Lúa Design</title>
<meta name="description" content="{desc} Hecho a mano en Cali, Colombia. Precio: {price_fmt} COP. Envíos nacionales.">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="product">
<meta property="og:title" content="{name} — Lúa Design">
<meta property="og:description" content="{desc} Precio: {price_fmt} COP">
<meta property="og:image" content="{image_url}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="1200">
<meta property="og:url" content="{canonical}">
<meta property="og:locale" content="es_CO">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{name} — Lúa Design">
<meta name="twitter:description" content="{desc} Precio: {price_fmt} COP">
<meta name="twitter:image" content="{image_url}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@300;400;600&family=Inter:wght@300;400;500;600&display=swap" rel="stylesheet">
<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": "{name}",
  "description": "{desc}",
  "image": ["{image_url}"],
  "sku": "{product_code}",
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
  .topbar {{ padding: 1.25rem 1.5rem; border-bottom: 1px solid #E8E5DF; background: #FFFFFF; display: flex; justify-content: space-between; align-items: center; }}
  .topbar a {{ text-decoration: none; color: #0A0A0A; font-family: 'Cormorant Garamond', serif; font-size: 1.5rem; letter-spacing: 0.08em; }}
  .topbar .back {{ font-family: 'Inter', sans-serif; font-size: 0.75rem; letter-spacing: 0.2em; text-transform: uppercase; color: #555555; }}
  .wrap {{ max-width: 1000px; margin: 3rem auto; padding: 0 1.5rem; display: grid; grid-template-columns: 1fr; gap: 2.5rem; }}
  @media (min-width: 768px) {{ .wrap {{ grid-template-columns: 1fr 1fr; align-items: center; }} }}
  .photo img {{ width: 100%; height: auto; display: block; border-radius: 2px; box-shadow: 0 20px 50px rgba(10,10,10,0.08); }}
  .tag {{ font-size: 10px; letter-spacing: 0.35em; text-transform: uppercase; color: #B8935A; margin-bottom: 0.75rem; display: inline-block; }}
  h1 {{ font-family: 'Cormorant Garamond', serif; font-size: 3rem; font-weight: 400; line-height: 1.1; margin-bottom: 0.65rem; }}
  .price {{ font-family: 'Cormorant Garamond', serif; font-size: 2rem; color: #0A0A0A; margin-bottom: 1rem; }}
  .desc {{ color: #555555; font-size: 0.95rem; margin-bottom: 1rem; }}
  .stock {{ font-size: 0.72rem; letter-spacing: 0.2em; text-transform: uppercase; color: #8A6A3B; margin-bottom: 1.25rem; }}
  .label {{ display: block; font-size: 10px; letter-spacing: 0.28em; text-transform: uppercase; color: #555555; margin-bottom: 0.4rem; }}
  .select {{ width: 100%; padding: 0.8rem 0.95rem; border: 1px solid #DCD7CE; background: #FFFFFF; font-size: 0.8rem; letter-spacing: 0.1em; text-transform: uppercase; margin-bottom: 1.1rem; outline: none; }}
  .select:focus {{ border-color: #B8935A; }}
  .methods {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.5rem; margin-bottom: 1.25rem; }}
  .method-btn {{ border: 1px solid #DCD7CE; background: #FFFFFF; padding: 0.65rem 0.35rem; font-size: 0.68rem; letter-spacing: 0.14em; text-transform: uppercase; color: #555555; }}
  .method-btn.active {{ background: #0A0A0A; color: #FFFFFF; border-color: #0A0A0A; font-weight: 600; }}
  .meta {{ border-top: 1px solid #E8E5DF; border-bottom: 1px solid #E8E5DF; padding: 1rem 0; margin: 1.5rem 0; font-size: 0.85rem; color: #555555; }}
  .meta p {{ margin-bottom: 0.4rem; }}
  .meta strong {{ color: #0A0A0A; font-weight: 500; }}
  .btn {{ display: inline-block; background: #0A0A0A; color: #FFFFFF; text-decoration: none; border: 1px solid #0A0A0A; padding: 1rem 2rem; font-size: 0.75rem; letter-spacing: 0.25em; text-transform: uppercase; font-weight: 600; transition: background 0.3s ease; text-align: center; width: 100%; margin-bottom: 0.7rem; }}
  .btn:hover {{ background: #B8935A; border-color: #B8935A; }}
  .btn-outline {{ display: inline-block; background: #FFFFFF; color: #0A0A0A; border: 1px solid #0A0A0A; padding: 0.9rem 1.5rem; font-size: 0.72rem; letter-spacing: 0.22em; text-transform: uppercase; font-weight: 500; text-align: center; width: 100%; }}
  .btn-outline:hover {{ border-color: #B8935A; color: #B8935A; }}
  .secondary {{ display: block; text-align: center; margin-top: 1rem; font-size: 0.75rem; letter-spacing: 0.15em; text-transform: uppercase; color: #555555; text-decoration: none; }}
  .toast {{ position: fixed; bottom: 24px; left: 50%; transform: translateX(-50%) translateY(16px); background: #0A0A0A; color: #FFFFFF; padding: 0.8rem 1.5rem; border-radius: 999px; font-size: 0.82rem; opacity: 0; pointer-events: none; transition: all 0.3s ease; }}
  .toast.show {{ opacity: 1; transform: translateX(-50%) translateY(0); }}
</style>
</head>
<body>
  <header class="topbar">
    <a href="/">Lúa Design</a>
    <a href="/#coleccion" class="back">← Ver colección</a>
  </header>
  <main class="wrap">
    <div class="photo">
      <img src="{image_url}" alt="Bolso {name} de crochet hecho a mano en Cali por Lúa Design">
    </div>
    <div>
      <span class="tag">{tag}</span>
      <h1>{name}</h1>
      <p class="price">{price_fmt} COP</p>
      <p class="desc">{desc}</p>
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
        <p><strong>Envíos:</strong> Gratis desde $300.000 COP (Cali y toda Colombia)</p>
      </div>

      <a href="{wa_url}" target="_blank" rel="noopener noreferrer" class="secondary">Consultar dudas directo con Martha</a>
      <a href="/#coleccion" class="secondary">Explorar las 13 piezas de la colección</a>
    </div>
  </main>
  <div id="toast" class="toast">Añadido a tu bolsa</div>

  <script>
    const PRODUCT = {product_json};
    let selectedMethod = 'WhatsApp';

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
      const color = document.getElementById('colorSelect').value;
      const cart = JSON.parse(localStorage.getItem('lua_cart') || '[]');
      const existing = cart.find(i => i.code === PRODUCT.code && i.color === color);
      if (existing) existing.qty++;
      else cart.push({{ code: PRODUCT.code, color, qty: 1 }});
      localStorage.setItem('lua_cart', JSON.stringify(cart));
      showToast(`${{PRODUCT.name}} (${{color}}) añadido a tu bolsa`);
    }});

    document.getElementById('buyNowBtn').addEventListener('click', () => {{
      const color = document.getElementById('colorSelect').value;
      const priceFmt = '$' + PRODUCT.price.toLocaleString('es-CO');
      const msg =
        `Hola Martha, quiero comprar esta pieza en Lúa Design:\\n\\n` +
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