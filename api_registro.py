from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr, field_validator
from enum import Enum
from typing import Optional
import uvicorn

# =============================================================================
# DEFINICIONES Y MODELOS
# =============================================================================

class Rol(str, Enum):
    USUARIO = "usuario"
    ADMIN = "admin"


class UserCreate(BaseModel):
    """Modelo para la creación de un nuevo usuario con validaciones."""
    email: EmailStr
    password: str
    full_name: Optional[str] = None
    rol: Optional[Rol] = Rol.USUARIO  # Por defecto es 'usuario'

    @field_validator("password")
    @classmethod
    def validar_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("La contraseña debe tener al menos 8 caracteres")
        return v


class UserResponse(BaseModel):
    """Modelo para la respuesta de registro exitoso."""
    message: str
    user_id: str
    email: str
    full_name: Optional[str] = None
    rol: Rol


# Inicializamos la aplicación FastAPI
app = FastAPI(
    title="API de Registro de Usuarios Completa",
    version="1.0.0",
    description="API para el registro de usuarios con soporte de nombres, roles y validaciones."
)

# Base de datos simulada en memoria
users_db: dict[str, dict] = {}


# =============================================================================
# ENDPOINTS
# =============================================================================

@app.post("/users/register", response_model=UserResponse, status_code=201)
def register_user(user_data: UserCreate):
    """
    Registra un nuevo usuario en el sistema.
    
    - **email**: Correo electrónico válido.
    - **password**: Contraseña (mínimo 8 caracteres).
    - **full_name**: Nombre completo del usuario (opcional).
    - **rol**: Rol del usuario (`usuario` por defecto o `admin`).
    """
    # Verificar si el usuario ya existe
    if user_data.email in users_db:
        raise HTTPException(
            status_code=409,
            detail="El usuario con este email ya existe"
        )

    # Generar un ID de usuario simple basado en la cantidad de registros
    user_id = str(len(users_db) + 1)

    # Guardar en la base de datos simulada
    users_db[user_data.email] = {
        "user_id": user_id,
        "email": user_data.email,
        "password": user_data.password,  # Nota: En producción usa hashing (ej. bcrypt)
        "full_name": user_data.full_name,
        "rol": user_data.rol.value
    }

    # Retornar respuesta exitosa
    return UserResponse(
        message="Usuario registrado exitosamente",
        user_id=user_id,
        email=user_data.email,
        full_name=user_data.full_name,
        rol=user_data.rol
    )


@app.get("/health")
def health_check():
    """Endpoint de verificación de estado de la API."""
    return {"status": "healthy"}


# =============================================================================
# INSTRUCCIONES DE EJECUCIÓN Y PRUEBA
# =============================================================================
if __name__ == "__main__":
    # 1. INSTALACIÓN DE DEPENDENCIAS:
    #    pip install fastapi uvicorn pydantic[email]
    #
    # 2. EJECUTAR EL SERVIDOR:
    #    uvicorn main:app --reload --host 0.0.0.0 --port 8000
    #
    # 3. PROBAR CON CURL (Registro con nombre completo y rol por defecto):
    #    curl -X POST http://localhost:8000/users/register \
    #      -H "Content-Type: application/json" \
    #      -d '{
    #        "email": "juan.perez@example.com",
    #        "password": "securepass123",
    #        "full_name": "Juan Pérez"
    #      }'
    #
    # 4. PROBAR CON CURL (Registro con rol de administrador):
    #    curl -X POST http://localhost:8000/users/register \
    #      -H "Content-Type: application/json" \
    #      -d '{
    #        "email": "admin@example.com",
    #        "password": "adminsecure123",
    #        "full_name": "Administrador General",
    #        "rol": "admin"
    #      }'
    #
    # 5. DOCUMENTACIÓN INTERACTIVA:
    #    - Swagger UI: http://localhost:8000/docs
    #    - ReDoc: http://localhost:8000/redoc
    
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)