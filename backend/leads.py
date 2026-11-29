from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from datetime import datetime
import json
import os

router = APIRouter()

# Modelo de datos para el formulario de asesoría
class Lead(BaseModel):
    nombre: str
    email: str
    telefono: str
    mensaje: str

# Función para guardar el lead (En este MVP lo guardamos en un JSON local)
# Más adelante podemos conectarlo a Supabase, MongoDB o enviarlo por email/WhatsApp
def save_lead(lead: Lead):
    # Crear carpeta de datos si no existe
    data_dir = "data"
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
    
    # Guardar en un archivo JSON (ideal para empezar sin base de datos compleja)
    file_path = os.path.join(data_dir, "leads.json")
    
    leads_data = []
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            leads_data = json.load(f)
            
    # Añadir el nuevo lead con fecha y hora
    new_lead = lead.dict()
    new_lead["fecha_registro"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    leads_data.append(new_lead)
    
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(leads_data, f, ensure_ascii=False, indent=4)
        
    return True

# Endpoint POST para recibir los datos del formulario
@router.post("/leads")
def create_lead(lead: Lead):
    try:
        # Validación básica
        if not lead.nombre or not lead.email or not lead.telefono:
            raise HTTPException(status_code=400, detail="Faltan datos obligatorios")
            
        # Guardar el lead
        save_lead(lead)
        
        # Opcional: Aquí podrías agregar código para enviar un email o un mensaje de WhatsApp a la dueña
        
        return {
            "status": "success", 
            "message": f"¡Gracias {lead.nombre}! Hemos recibido tu solicitud de asesoría. Te contactaremos pronto al {lead.telefono}."
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))