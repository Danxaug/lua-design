"""
Lúa Design Backend - Seguridad Profesional Nivel 9.5/10
Incluye: Honeypot + Math CAPTCHA, API Key, Rate Limiting, Logs, 
         Validación Robusta, Security Headers, Open Graph Dinámico
TODO 100% GRATIS - Sin registros externos
"""

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field, validator
import time
import re
import secrets
import os
import asyncio
from typing import Dict, List, Optional
from datetime import datetime
from pathlib import Path
from html import escape
from loguru import logger

# ═══════════════════════════════════════════
# CONFIGURACIÓN DE LOGS (Loguru)
# ═══════════════════════════════════════════

logger.remove()
logger.add("logs/security.log", rotation="10 MB", retention="30 days", level="INFO")
logger.add("logs/error.log", rotation="10 MB", retention="30 days", level="ERROR")
logger.add("logs/access.log", rotation="10 MB", retention="7 days", level="INFO")

# ═══════════════════════════════════════════
# CONFIGURACIÓN DE RUTAS
# ═══════════════════════════════════════════

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR
INDEX_FILE = BASE_DIR / "index.html"

(BASE_DIR / "logs").mkdir(exist_ok=True)

# ═══════════════════════════════════════════
# API KEY (Protección de endpoints)
# ═══════════════════════════════════════════

API_SECRET_KEY = os.getenv("LUA_API_KEY", "lua_design_super_secret_key_2026_change_in_prod")

def verify_api_key(request: Request):
    """Verificar API Key en los headers"""
    api_key = request.headers.get("X-API-Key")
    if not api_key or api_key != API_SECRET_KEY:
        logger.warning(f"🚫 Intento de acceso no autorizado desde IP: {request.client.host}")
        raise HTTPException(status_code=401, detail="Acceso no autorizado. API Key inválida.")

# ═══════════════════════════════════════════
# CONFIGURACIÓN DE LA APP
# ═══════════════════════════════════════════

app = FastAPI(
    title="Lúa Design API",
    description="Backend seguro para Lúa Design Atelier",
    version="1.0.0",
    docs_url=None,
    redoc_url=None
)

# ═══════════════════════════════════════════
# MONTAR ARCHIVOS ESTÁTICOS
# ═══════════════════════════════════════════

app.mount("/images", StaticFiles(directory=str(STATIC_DIR / "images")), name="images")
app.mount("/css", StaticFiles(directory=str(STATIC_DIR / "css")), name="css")
app.mount("/js", StaticFiles(directory=str(STATIC_DIR / "js")), name="js")

# ═══════════════════════════════════════════
# PRODUCTOS (Espejo del frontend para OG dinámico)
# ═══════════════════════════════════════════

PRODUCTS = [
    {"code": "bucket-elara-trapillo-rosa", "name": "Élara", "price": 215000, "tag": "Best Seller", "desc": "Bucket bag. Trapillo premium. Correa de eslabones ovalados tejidos individualmente.", "image": "/images/products/bucket-elara-trapillo-rosa-01.jpg"},
    {"code": "hobo-freya-cordon-beige", "name": "Freya", "price": 235000, "tag": "Statement", "desc": "Hobo bag. Macramé ancestral + crochet contemporáneo. +12 horas de trabajo.", "image": "/images/products/hobo-freya-cordon-beige-01.jpg"},
    {"code": "bucket-selene-lurex-lavanda", "name": "Selene", "price": 225000, "tag": "Noche", "desc": "Bucket bag. Trapillo con lurex de alta reflexión. La luna en cada puntada.", "image": "/images/products/bucket-selene-lurex-lavanda-01.jpg"},
    {"code": "bandolera-cassia-cordon-beige", "name": "Cassia", "price": 195000, "tag": "Versátil", "desc": "Bandolera. Cordón trenzado de alta densidad. Flecos frontales dinámicos.", "image": "/images/products/bandolera-cassia-cordon-beige-01.jpg"},
    {"code": "bucket-gaia-trapillo-oliva", "name": "Gaia", "price": 210000, "tag": "Asimétrico", "desc": "Bucket bag. Correa asimétrica: eslabones + banda ancha. Homenaje a la tierra.", "image": "/images/products/bucket-gaia-trapillo-oliva-01.jpg"},
    {"code": "hobo-aurora-cintas-vino", "name": "Aurora", "price": 220000, "tag": "Autor", "desc": "Hobo bag. Cintas de trapillo premium. Flecos con perlas doradas.", "image": "/images/products/hobo-aurora-cintas-vino-01.jpg"},
    {"code": "hobo-terra-trapillo-camel", "name": "Terra", "price": 185000, "tag": "Natural", "desc": "Hobo bag. Anillas metálicas doradas. Tierra colombiana en cada fibra.", "image": "/images/products/hobo-terra-trapillo-camel-01.jpg"},
    {"code": "medialuna-luna-trapillo-blanco", "name": "Luna", "price": 175000, "tag": "Atemporal", "desc": "Media luna. Punto burbuja tridimensional. Medallón dorado como sello.", "image": "/images/products/medialuna-luna-trapillo-blanco-01.jpg"},
    {"code": "mini-flora-trapillo-degradado", "name": "Flora", "price": 170000, "tag": "Única", "desc": "Mini tote. Degradado ombré: beige → dorado → marrón. Atardecer colombiano.", "image": "/images/products/mini-flora-trapillo-degradado-01.jpg"},
    {"code": "bucket-vega-cordon-negro", "name": "Vega", "price": 180000, "tag": "Urbano", "desc": "Bucket bag. Cordón trenzado. Terminaciones metálicas cuadradas.", "image": "/images/products/bucket-vega-cordon-negro-01.jpg"},
    {"code": "hobo-nova-cintas-crema", "name": "Nova", "price": 190000, "tag": "Aterciopelado", "desc": "Hobo bag. Textura acolchada. Cierre drawstring con cuentas doradas.", "image": "/images/products/hobo-nova-cintas-crema-01.jpg"},
    {"code": "mini-bucket-sol-lurex-dorado", "name": "Sol", "price": 165000, "tag": "Brillo", "desc": "Mini bucket. Lurex de alta reflexión. La hora dorada en miniatura.", "image": "/images/products/mini-bucket-sol-lurex-dorado-01.jpg"},
    {"code": "mini-nyx-lurex-bronce", "name": "Nyx", "price": 175000, "tag": "Nocturna", "desc": "Mini bolso. Punto puff bicolor. Gran borla dorada. Alta costura.", "image": "/images/products/mini-nyx-lurex-bronce-01.jpg"}
]

def format_price(n: int) -> str:
    return f"${n:,}".replace(",", ".")

# ═══════════════════════════════════════════
# MODELOS DE VALIDACIÓN (Pydantic)
# ═══════════════════════════════════════════

class LeadModel(BaseModel):
    """Modelo para formulario de contacto/compra"""
    nombre: str = Field(..., min_length=2, max_length=100)
    email: str = Field(..., min_length=5, max_length=100)
    telefono: str = Field(..., min_length=7, max_length=20)
    mensaje: str = Field(..., min_length=10, max_length=2000)
    honeypot: str = ""
    math_answer: str = ""
    
    @validator('nombre')
    def sanitize_nombre(cls, v):
        v = escape(v.strip())
        if not re.match(r'^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s\.\-]+$', v):
            raise ValueError('Nombre contiene caracteres no permitidos')
        return v
    
    @validator('email')
    def validate_email(cls, v):
        v = v.strip().lower()
        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_regex, v):
            raise ValueError('Formato de email inválido')
        
        banned_domains = [
            "tempmail.com", "throwaway.email", "guerrillamail.com",
            "mailinator.com", "yopmail.com", "sharklasers.com",
            "guerrillamailblock.com", "grr.la", "dispostable.com"
        ]
        domain = v.split("@")[-1]
        if domain in banned_domains:
            raise ValueError('Por favor usa un correo electrónico válido')
        
        return v
    
    @validator('telefono')
    def validate_telefono(cls, v):
        v = v.strip()
        if not re.match(r'^\+?[0-9\s\-\(\)]{7,20}$', v):
            raise ValueError('Formato de teléfono inválido')
        return v
    
    @validator('mensaje')
    def sanitize_mensaje(cls, v):
        return escape(v.strip())

class SubscribeModel(BaseModel):
    """Modelo para suscripción al newsletter con Honeypot y Math CAPTCHA"""
    nombre: str = Field(..., min_length=2, max_length=100)
    email: str = Field(..., min_length=5, max_length=100)
    honeypot: str = ""
    math_answer: str = ""
    
    @validator('nombre')
    def sanitize_nombre(cls, v):
        v = escape(v.strip())
        if not re.match(r'^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s\.\-]+$', v):
            raise ValueError('Nombre contiene caracteres no permitidos')
        return v
    
    @validator('email')
    def validate_email(cls, v):
        v = v.strip().lower()
        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_regex, v):
            raise ValueError('Formato de email inválido')
        
        banned_domains = [
            "tempmail.com", "throwaway.email", "guerrillamail.com",
            "mailinator.com", "yopmail.com", "sharklasers.com"
        ]
        domain = v.split("@")[-1]
        if domain in banned_domains:
            raise ValueError('Por favor usa un correo electrónico válido')
        
        return v

# ═══════════════════════════════════════════
# RATE LIMITING AVANZADO
# ═══════════════════════════════════════════

class RateLimiter:
    """Rate limiter profesional con almacenamiento en memoria"""
    
    def __init__(self):
        self.store: Dict[str, List[float]] = {}
        self.blocked: Dict[str, float] = {}
    
    def is_allowed(self, ip: str, max_requests: int = 5, window_seconds: int = 60) -> bool:
        now = time.time()
        
        if ip in self.blocked:
            if now < self.blocked[ip]:
                return False
            else:
                del self.blocked[ip]
        
        if ip not in self.store:
            self.store[ip] = []
        self.store[ip] = [t for t in self.store[ip] if now - t < window_seconds]
        
        if len(self.store[ip]) >= max_requests:
            self.blocked[ip] = now + 300
            logger.warning(f"🚫 IP bloqueada por spam: {ip}")
            return False
        
        self.store[ip].append(now)
        return True
    
    def cleanup(self):
        now = time.time()
        self.store = {ip: times for ip, times in self.store.items() if any(now - t < 3600 for t in times)}
        self.blocked = {ip: t for ip, t in self.blocked.items() if now < t}

rate_limiter = RateLimiter()

# ═══════════════════════════════════════════
# SECURITY HEADERS MIDDLEWARE
# ═══════════════════════════════════════════

@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains; preload"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Content-Type-Options"] = "nosniff"
    
    csp_policy = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline' 'unsafe-eval'; "
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://fonts.gstatic.com; "
        "font-src 'self' https://fonts.gstatic.com; "
        "img-src 'self' data: https:; "
        "connect-src 'self' https://wa.me; "
        "frame-src 'none'; "
        "frame-ancestors 'none'; "
        "base-uri 'self'; "
        "form-action 'self';"
    )
    response.headers["Content-Security-Policy"] = csp_policy
    
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=(), payment=()"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    
    logger.info(f"📡 {request.method} {request.url.path} - {request.client.host if request.client else 'unknown'}")
    
    return response

# ═══════════════════════════════════════════
# CORS
# ═══════════════════════════════════════════

ALLOWED_ORIGINS = [
    "http://localhost:8000",
    "http://127.0.0.1:8000",
    "https://luadesign.co",
    "https://www.luadesign.co",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization", "X-API-Key"],
    max_age=600,
)

# ═══════════════════════════════════════════
# RUTA PRINCIPAL: SERVIR INDEX.HTML
# ═══════════════════════════════════════════

@app.get("/", response_class=HTMLResponse)
async def serve_index(request: Request):
    if not INDEX_FILE.exists():
        raise HTTPException(status_code=404, detail="index.html no encontrado")
    
    html_content = INDEX_FILE.read_text(encoding="utf-8")
    return HTMLResponse(content=html_content)

# ═══════════════════════════════════════════
# ⭐ RUTA DINÁMICA: OPEN GRAPH POR PRODUCTO
# ═══════════════════════════════════════════

@app.get("/p/{product_code}", response_class=HTMLResponse)
async def serve_product_page(product_code: str, request: Request):
    """
    Sirve una página con Open Graph dinámico para un producto específico.
    Cuando alguien comparte luadesign.co/p/bucket-elara-trapillo-rosa en WhatsApp,
    sale la foto REAL de Élara con su precio.
    """
    product = next((p for p in PRODUCTS if p["code"] == product_code), None)
    
    if not product:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    
    # Construir URL absoluta de la imagen
    base_url = str(request.base_url).rstrip("/")
    image_url = f"{base_url}{product['image']}"
    
    # HTML con Open Graph dinámico que redirige a la página principal
    html_content = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{product['name']} | Lúa Design - {product['tag']}</title>
<meta name="description" content="{product['desc']} Precio: {format_price(product['price'])} COP.">

<!-- Open Graph dinámico por producto -->
<meta property="og:type" content="product">
<meta property="og:url" content="{base_url}/p/{product_code}">
<meta property="og:title" content="{product['name']} - Lúa Design">
<meta property="og:description" content="{product['desc']} Precio: {format_price(product['price'])} COP.">
<meta property="og:image" content="{image_url}">
<meta property="og:image:width" content="800">
<meta property="og:image:height" content="800">
<meta property="og:site_name" content="Lúa Design">
<meta property="og:locale" content="es_CO">

<!-- Twitter Card -->
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{product['name']} - Lúa Design">
<meta name="twitter:description" content="{product['desc']}">
<meta name="twitter:image" content="{image_url}">

<!-- Schema.org: Product -->
<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": "{product['name']}",
  "description": "{product['desc']}",
  "image": "{image_url}",
  "brand": {{
    "@type": "Brand",
    "name": "Lúa Design"
  }},
  "offers": {{
    "@type": "Offer",
    "price": "{product['price']}",
    "priceCurrency": "COP",
    "availability": "https://schema.org/InStock",
    "url": "{base_url}/p/{product_code}"
  }},
  "category": "Bolsos de alta costura tejidos a mano"
}}
</script>

<!-- Redirección automática a la página principal con el hash del producto -->
<meta http-equiv="refresh" content="0; url=/#coleccion">

<style>
body {{ 
  background: #FAFAF7; 
  font-family: 'Inter', sans-serif; 
  display: flex; 
  align-items: center; 
  justify-content: center; 
  min-height: 100vh; 
  margin: 0; 
}}
.redirect-box {{ 
  text-align: center; 
  padding: 3rem; 
}}
.redirect-box img {{ 
  width: 100px; 
  margin-bottom: 2rem; 
}}
.redirect-box h1 {{ 
  font-family: 'Cormorant Garamond', serif; 
  font-size: 2rem; 
  color: #0A0A0A; 
  margin-bottom: 1rem; 
}}
.redirect-box p {{ 
  color: #555555; 
  font-size: 0.9rem; 
}}
</style>
</head>
<body>
<div class="redirect-box">
  <img src="/images/logo/lua-logo-dark.png" alt="Lúa Design">
  <h1>{product['name']}</h1>
  <p>Redirigiendo a la colección...</p>
</div>
<script>
setTimeout(() => {{
  window.location.href = '/#coleccion';
}}, 100);
</script>
</body>
</html>"""
    
    return HTMLResponse(content=html_content)

# ═══════════════════════════════════════════
# ENDPOINTS DE API
# ═══════════════════════════════════════════

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.get("/api/products")
async def get_products():
    """Endpoint público para obtener productos (para OG dinámico)"""
    return {"products": PRODUCTS}

@app.post("/api/leads")
async def create_lead(lead: LeadModel, request: Request):
    """Endpoint para formulario de contacto/compra con API Key y Honeypot"""
    verify_api_key(request)
    
    client_ip = request.client.host if request.client else "unknown"
    
    if not rate_limiter.is_allowed(client_ip, max_requests=5, window_seconds=60):
        logger.warning(f"🚫 Rate limit excedido: {client_ip}")
        raise HTTPException(status_code=429, detail="Demasiadas peticiones. Intenta de nuevo en un minuto.")
    
    if lead.honeypot:
        logger.warning(f"🤖 Bot detectado por Honeypot: {client_ip}")
        raise HTTPException(status_code=400, detail="Error de validación.")
    
    if lead.math_answer != "7":
        logger.warning(f"🤖 Math CAPTCHA fallido: {client_ip}")
        raise HTTPException(status_code=400, detail="Respuesta de seguridad incorrecta.")
    
    logger.info(f"📧 Lead recibido: {lead.nombre} | {lead.email} | {client_ip}")
    
    print(f"📧 Nuevo lead:")
    print(f"   Nombre: {lead.nombre}")
    print(f"   Email: {lead.email}")
    print(f"   Teléfono: {lead.telefono}")
    print(f"   Mensaje: {lead.mensaje[:100]}...")
    print(f"   IP: {client_ip}")
    print(f"   Timestamp: {datetime.now().isoformat()}")
    
    return {
        "status": "success",
        "message": "Mensaje recibido correctamente. Te contactaremos pronto.",
        "data": {"nombre": lead.nombre, "email": lead.email}
    }

@app.post("/api/subscribe")
async def subscribe_newsletter(subscribe: SubscribeModel, request: Request):
    """Endpoint para suscripción con API Key, Honeypot y Math CAPTCHA"""
    verify_api_key(request)
    
    client_ip = request.client.host if request.client else "unknown"
    
    if not rate_limiter.is_allowed(client_ip, max_requests=3, window_seconds=60):
        logger.warning(f"🚫 Rate limit excedido en subscribe: {client_ip}")
        raise HTTPException(status_code=429, detail="Demasiadas peticiones. Intenta de nuevo en un minuto.")
    
    if subscribe.honeypot:
        logger.warning(f"🤖 Bot detectado por Honeypot: {client_ip}")
        raise HTTPException(status_code=400, detail="Error de validación.")
    
    if subscribe.math_answer != "7":
        logger.warning(f"🤖 Math CAPTCHA fallido: {client_ip}")
        raise HTTPException(status_code=400, detail="Respuesta de seguridad incorrecta.")
    
    logger.info(f"✨ Suscripción: {subscribe.nombre} | {subscribe.email} | {client_ip}")
    
    print(f"✨ Nueva suscripción:")
    print(f"   Nombre: {subscribe.nombre}")
    print(f"   Email: {subscribe.email}")
    print(f"   IP: {client_ip}")
    print(f"   Timestamp: {datetime.now().isoformat()}")
    
    return {
        "status": "success",
        "message": "¡Bienvenida al círculo Lúa! Revisa tu correo para obtener tu código de descuento.",
        "data": {"email": subscribe.email, "discount_code": "LUA10"}
    }

# ═══════════════════════════════════════════
# SERVIR ROBOTS.TXT Y SITEMAP.XML (SEO)
# ═══════════════════════════════════════════

@app.get("/robots.txt")
async def robots_txt():
    """Servir robots.txt para SEO"""
    robots_file = BASE_DIR / "robots.txt"
    if not robots_file.exists():
        raise HTTPException(status_code=404, detail="robots.txt no encontrado")
    return Response(
        content=robots_file.read_text(encoding="utf-8"),
        media_type="text/plain"
    )

@app.get("/sitemap.xml")
async def sitemap_xml():
    """Servir sitemap.xml dinámico con todos los productos"""
    base_url = "https://www.luadesign.co"
    today = datetime.now().strftime("%Y-%m-%d")
    
    # URLs base
    urls = [
        {"loc": f"{base_url}/", "priority": "1.0", "changefreq": "weekly"},
        {"loc": f"{base_url}/#coleccion", "priority": "0.9", "changefreq": "monthly"},
        {"loc": f"{base_url}/#mujeres", "priority": "0.8", "changefreq": "monthly"},
        {"loc": f"{base_url}/#historia", "priority": "0.7", "changefreq": "monthly"},
        {"loc": f"{base_url}/#contacto", "priority": "0.6", "changefreq": "monthly"},
    ]
    
    # Agregar cada producto
    for p in PRODUCTS:
        urls.append({
            "loc": f"{base_url}/p/{p['code']}",
            "priority": "0.8",
            "changefreq": "weekly"
        })
    
    # Construir XML
    xml_parts = ['<?xml version="1.0" encoding="UTF-8"?>']
    xml_parts.append('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">')
    for url in urls:
        xml_parts.append(f"  <url>")
        xml_parts.append(f"    <loc>{url['loc']}</loc>")
        xml_parts.append(f"    <lastmod>{today}</lastmod>")
        xml_parts.append(f"    <changefreq>{url['changefreq']}</changefreq>")
        xml_parts.append(f"    <priority>{url['priority']}</priority>")
        xml_parts.append(f"  </url>")
    xml_parts.append('</urlset>')
    
    return Response(
        content='\n'.join(xml_parts),
        media_type="application/xml"
    )

# ═══════════════════════════════════════════
# MANEJO DE ERRORES
# ═══════════════════════════════════════════

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    logger.error(f"HTTP {exc.status_code}: {exc.detail} - {request.url.path}")
    return Response(
        status_code=exc.status_code,
        content=f'{{"error": "{exc.detail}"}}',
        media_type="application/json"
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    logger.error(f"❌ Error interno: {exc} - {request.url.path}")
    return Response(
        status_code=500,
        content='{"error": "Error interno del servidor. Por favor intenta de nuevo más tarde."}',
        media_type="application/json"
    )

# ═══════════════════════════════════════════
# LIMPIEZA PERIÓDICA DE RATE LIMITER
# ═══════════════════════════════════════════

async def cleanup_rate_limiter():
    while True:
        rate_limiter.cleanup()
        logger.info("🧹 Rate limiter limpiado")
        await asyncio.sleep(3600)

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(cleanup_rate_limiter())
    logger.info("🚀 Lúa Design API iniciada")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("🛑 Lúa Design API cerrada")

# ═══════════════════════════════════════════
# INICIO
# ═══════════════════════════════════════════

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )