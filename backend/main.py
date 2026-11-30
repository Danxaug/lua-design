"""
Lúa Design Backend - Versión final para Vercel
Compatible con serverless, sin StaticFiles
"""

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field, validator
import time
import re
import os
import asyncio
from typing import Dict, List
from datetime import datetime
from html import escape
from loguru import logger

# ═══════════════════════════════════════════
# LOGS
# ═══════════════════════════════════════════

logger.remove()
logger.add("logs/security.log", rotation="10 MB", retention="30 days", level="INFO")
logger.add("logs/error.log", rotation="10 MB", retention="30 days", level="ERROR")

os.makedirs("logs", exist_ok=True)

# ═══════════════════════════════════════════
# API KEY
# ═══════════════════════════════════════════

API_SECRET_KEY = os.getenv("LUA_API_KEY", "lua_design_super_secret_key_2026_change_in_prod")

def verify_api_key(request: Request):
    api_key = request.headers.get("X-API-Key")
    if not api_key or api_key != API_SECRET_KEY:
        logger.warning(f"🚫 Acceso no autorizado: {request.client.host}")
        raise HTTPException(status_code=401, detail="Acceso no autorizado.")

# ═══════════════════════════════════════════
# APP
# ═══════════════════════════════════════════

app = FastAPI(
    title="Lúa Design API",
    version="1.0.0",
    docs_url=None,
    redoc_url=None
)

# ═══════════════════════════════════════════
# PRODUCTOS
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
# MODELOS
# ═══════════════════════════════════════════

class LeadModel(BaseModel):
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
            raise ValueError('Nombre inválido')
        return v
    
    @validator('email')
    def validate_email(cls, v):
        v = v.strip().lower()
        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', v):
            raise ValueError('Email inválido')
        banned = ["tempmail.com", "throwaway.email", "guerrillamail.com", "mailinator.com", "yopmail.com"]
        if v.split("@")[-1] in banned:
            raise ValueError('Email no válido')
        return v
    
    @validator('telefono')
    def validate_telefono(cls, v):
        if not re.match(r'^\+?[0-9\s\-\(\)]{7,20}$', v.strip()):
            raise ValueError('Teléfono inválido')
        return v.strip()
    
    @validator('mensaje')
    def sanitize_mensaje(cls, v):
        return escape(v.strip())

class SubscribeModel(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=100)
    email: str = Field(..., min_length=5, max_length=100)
    honeypot: str = ""
    math_answer: str = ""
    
    @validator('nombre')
    def sanitize_nombre(cls, v):
        v = escape(v.strip())
        if not re.match(r'^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s\.\-]+$', v):
            raise ValueError('Nombre inválido')
        return v
    
    @validator('email')
    def validate_email(cls, v):
        v = v.strip().lower()
        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', v):
            raise ValueError('Email inválido')
        banned = ["tempmail.com", "throwaway.email", "guerrillamail.com", "mailinator.com", "yopmail.com"]
        if v.split("@")[-1] in banned:
            raise ValueError('Email no válido')
        return v

# ═══════════════════════════════════════════
# RATE LIMITING
# ═══════════════════════════════════════════

class RateLimiter:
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
            return False
        self.store[ip].append(now)
        return True
    
    def cleanup(self):
        now = time.time()
        self.store = {ip: times for ip, times in self.store.items() if any(now - t < 3600 for t in times)}
        self.blocked = {ip: t for ip, t in self.blocked.items() if now < t}

rate_limiter = RateLimiter()

# ═══════════════════════════════════════════
# SECURITY HEADERS
# ═══════════════════════════════════════════

@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://fonts.gstatic.com; font-src 'self' https://fonts.gstatic.com; img-src 'self' data: https:; connect-src 'self' https://wa.me;"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    return response

# ═══════════════════════════════════════════
# CORS
# ═══════════════════════════════════════════

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ═══════════════════════════════════════════
# RUTAS
# ═══════════════════════════════════════════

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.get("/api/products")
async def get_products():
    return {"products": PRODUCTS}

@app.get("/p/{product_code}", response_class=HTMLResponse)
async def serve_product_page(product_code: str, request: Request):
    product = next((p for p in PRODUCTS if p["code"] == product_code), None)
    if not product:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    
    base_url = str(request.base_url).rstrip("/")
    image_url = f"{base_url}{product['image']}"
    
    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{product['name']} | Lúa Design</title>
<meta name="description" content="{product['desc']}">
<meta property="og:type" content="product">
<meta property="og:title" content="{product['name']} - Lúa Design">
<meta property="og:description" content="{product['desc']} Precio: {format_price(product['price'])} COP">
<meta property="og:image" content="{image_url}">
<meta property="og:url" content="{base_url}/p/{product_code}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{product['name']} - Lúa Design">
<meta name="twitter:image" content="{image_url}">
<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"Product","name":"{product['name']}","image":"{image_url}","offers":{{"@type":"Offer","price":"{product['price']}","priceCurrency":"COP","availability":"https://schema.org/InStock"}}}}
</script>
<meta http-equiv="refresh" content="0; url=/#coleccion">
<style>body{{background:#FAFAF7;font-family:Inter,sans-serif;display:flex;align-items:center;justify-content:center;min-height:100vh;margin:0}}.box{{text-align:center}}.box img{{width:100px;margin-bottom:2rem}}.box h1{{font-family:'Cormorant Garamond',serif;font-size:2rem;color:#0A0A0A}}</style>
</head>
<body><div class="box"><img src="/images/logo/lua-logo-dark.png" alt="Lúa"><h1>{product['name']}</h1><p>Redirigiendo...</p></div><script>setTimeout(()=>window.location.href='/#coleccion',100)</script></body>
</html>"""
    return HTMLResponse(content=html)

@app.post("/api/leads")
async def create_lead(lead: LeadModel, request: Request):
    verify_api_key(request)
    client_ip = request.client.host if request.client else "unknown"
    if not rate_limiter.is_allowed(client_ip, max_requests=5, window_seconds=60):
        raise HTTPException(status_code=429, detail="Demasiadas peticiones.")
    if lead.honeypot:
        raise HTTPException(status_code=400, detail="Error de validación.")
    if lead.math_answer != "7":
        raise HTTPException(status_code=400, detail="Respuesta incorrecta.")
    logger.info(f"📧 Lead: {lead.nombre} | {lead.email} | {client_ip}")
    return {"status": "success", "message": "Mensaje recibido."}

@app.post("/api/subscribe")
async def subscribe_newsletter(subscribe: SubscribeModel, request: Request):
    verify_api_key(request)
    client_ip = request.client.host if request.client else "unknown"
    if not rate_limiter.is_allowed(client_ip, max_requests=3, window_seconds=60):
        raise HTTPException(status_code=429, detail="Demasiadas peticiones.")
    if subscribe.honeypot:
        raise HTTPException(status_code=400, detail="Error de validación.")
    if subscribe.math_answer != "7":
        raise HTTPException(status_code=400, detail="Respuesta incorrecta.")
    logger.info(f"✨ Suscripción: {subscribe.nombre} | {subscribe.email}")
    return {"status": "success", "message": "¡Bienvenida!", "data": {"discount_code": "LUA10"}}

# ═══════════════════════════════════════════
# STARTUP
# ═══════════════════════════════════════════

async def cleanup_task():
    while True:
        rate_limiter.cleanup()
        await asyncio.sleep(3600)

@app.on_event("startup")
async def startup():
    asyncio.create_task(cleanup_task())
    logger.info("🚀 Lúa Design API iniciada en Vercel")