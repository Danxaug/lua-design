from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from datetime import datetime
import json
import os

# 1. CONFIGURACIÓN DE RUTAS PROFESIONAL
# Esto encuentra automáticamente la carpeta raíz LUAMILAN, sin importar dónde muevas el proyecto
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

app = FastAPI(title="Lúa Milano API", version="1.0.0")

# 2. SEGURIDAD CORS (Permite que la web hable con la API)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 3. MONTAR ARCHIVOS ESTÁTICOS (La magia para que se vean las fotos y estilos)
app.mount("/images", StaticFiles(directory=os.path.join(BASE_DIR, "images")), name="images")
app.mount("/css", StaticFiles(directory=os.path.join(BASE_DIR, "css")), name="css")
app.mount("/js", StaticFiles(directory=os.path.join(BASE_DIR, "js")), name="js")
app.mount("/videos", StaticFiles(directory=os.path.join(BASE_DIR, "videos")), name="videos")

# 4. MODELO DE DATOS (Formulario de Asesoría)
class Lead(BaseModel):
    nombre: str
    email: str
    telefono: str
    mensaje: str

# 5. LÓGICA PARA GUARDAR LOS DATOS
def save_lead(lead: Lead):
    # Guardamos los leads en una carpeta 'data' dentro de backend para mantener el orden
    data_dir = os.path.join(BASE_DIR, "backend", "data")
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
    
    file_path = os.path.join(data_dir, "leads.json")
    leads_data = []
    
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            leads_data = json.load(f)
            
    new_lead = lead.dict()
    new_lead["fecha_registro"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    leads_data.append(new_lead)
    
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(leads_data, f, ensure_ascii=False, indent=4)
    return True

# 6. RUTAS DE LA API (Backend)
@app.post("/api/leads")
def create_lead(lead: Lead):
    try:
        save_lead(lead)
        return {"status": "success", "message": f"¡Gracias {lead.nombre}! Te contactaremos pronto."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/test")
def test_api():
    return {"message": "API funcionando correctamente", "status": "online"}

# 7. RUTA PARA SERVIR LA PÁGINA WEB (Frontend)
@app.get("/")
async def read_root():
    index_path = os.path.join(BASE_DIR, "index.html")
    return FileResponse(index_path)

# 8. RUTA PARA EL FAVICON (Evita errores 404 en el navegador)
@app.get("/favicon.ico")
async def get_favicon():
    favicon_path = os.path.join(BASE_DIR, "images", "logo", "lua-favicon.png")
    if os.path.exists(favicon_path):
        return FileResponse(favicon_path)
    raise HTTPException(status_code=404, detail="Favicon not found")