# Clase Clara — Control de Clases, Asistencia y Pagos

Aplicación local para administrar alumnos, grupos, asistencia, actividades y pagos. Los datos y comprobantes se guardan localmente.

## Arranque con Docker (recomendado)

Instala Docker Desktop, abre PowerShell en la carpeta del proyecto y ejecuta:

```powershell
docker compose up --build
```

Abre [http://localhost:8000](http://localhost:8000). La base de datos y los comprobantes quedan en `./data`, incluso al reiniciar el contenedor. Para detenerlo usa `Ctrl+C`; para ejecutarlo en segundo plano, `docker compose up --build -d`.

## Arranque sin Docker

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # En Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Abre `http://127.0.0.1:8000`. La documentación de la API está en `http://127.0.0.1:8000/docs`.
