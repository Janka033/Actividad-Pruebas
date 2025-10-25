# Actividad: Sistema con 4 funcionalidades y TDD

Este repositorio contiene un sistema de gestión de tareas con 4 funcionalidades clave más allá de CRUD, desarrollado con TDD.

## Funcionalidades
1. Recomendación de siguiente tarea (score por prioridad + urgencia).
2. Detección de conflictos de agenda y sugerencia de franja disponible.
3. Búsqueda/filtrado avanzado con ordenación y paginación.
4. Reporte de productividad (totales, promedio lead time, por semana).

## Cómo ejecutar

### Requisitos
- Python 3.11+ (desarrollado con 3.13)

### Instalar dependencias (opcional si ya se instalaron en el entorno)
```powershell
# Dentro del entorno configurado (venv)
python -m pip install -r requirements.txt
```

### Ejecutar pruebas
```powershell
pytest -q
```

### Levantar la API (opcional)
```powershell
uvicorn app.api:create_app --factory --host 127.0.0.1 --port 8000 --reload
```

Abrir http://127.0.0.1:8000/docs para probar los endpoints.

## Documentación
- docs/plan_pruebas.md: Plan de pruebas ágil + cronograma simulado.
- docs/documentacion_tecnica.md: Descripción, arquitectura, tecnologías y metodología TDD.
