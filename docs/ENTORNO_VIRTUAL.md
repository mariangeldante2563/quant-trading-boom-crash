# Instrucciones para usar el entorno virtual

## Activar el entorno virtual:
```bash
# En PowerShell (Windows)
.\venv\Scripts\Activate.ps1

# En Command Prompt (Windows)
venv\Scripts\activate.bat

# En Linux/Mac
source venv/bin/activate
```

## Desactivar el entorno virtual:
```bash
deactivate
```

## Verificar que el entorno está activo:
- Deberías ver `(venv)` al inicio de la línea de comandos
- Ejecutar `python --version` para confirmar la versión de Python

## Instalar dependencias:
```bash
pip install -r requirements.txt
```

## Agregar nuevas dependencias:
```bash
pip install nombre_paquete
pip freeze > requirements.txt
```