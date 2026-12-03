# Devlisis Backend API

Backend corporativo para recepción de leads desde la landing de Devlisis.

## Stack

- Python 3.12
- FastAPI
- Pydantic V2
- MongoDB
- PyMongo
- Uvicorn
- python-dotenv

## Estructura

```text
app/
  api/
  services/
  schemas/
  models/
  repositories/
  core/
  database/
  utils/
  main.py
```

## Variables de entorno

1. Copiar `.env.example` a `.env`.
2. Configurar `MONGODB_URI` y `MONGODB_DB_NAME`.
2. Completar credenciales SMTP.

## Ejecución local

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

## Endpoints

- `GET /health`
- `POST /api/contact`
- `GET /api/contact` (protegido: requiere el encabezado `X-Admin-Key` igual a `ADMIN_API_KEY`; si no está configurada, responde 404)

## Docs

- Swagger: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Deploy en Vercel

Este repo ya incluye los archivos necesarios para desplegar FastAPI en Vercel:

- `api/index.py`
- `vercel.json`

### Pasos

1. Sube cambios al repositorio en GitHub.
2. En Vercel, selecciona **New Project** e importa este repositorio.
3. En **Environment Variables**, configura las mismas variables de `.env.example`.
4. Asegura acceso de red en MongoDB Atlas para Vercel.
5. Ejecuta el deploy.

### Variables mínimas requeridas

- `MONGODB_URI`
- `MONGODB_DB_NAME`
- `SMTP_HOST`
- `SMTP_PORT`
- `SMTP_USER`
- `SMTP_PASSWORD`
- `SMTP_FROM`
- `SMTP_USE_TLS`
- `FRONTEND_URL`
- `ADMIN_API_KEY` (opcional; sin ella no se pueden consultar los leads por la API)

### Verificación

- `GET /health`
- `POST /api/contact`
