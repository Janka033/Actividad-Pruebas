# Documentación Técnica

## Descripción del software
Pequeño sistema de gestión de tareas con funcionalidades avanzadas más allá de CRUD:
- Recomendación de la "siguiente tarea" basada en una puntuación (prioridad + urgencia).
- Detección de conflictos de agenda y sugerencia automática de franja no solapada.
- Búsqueda/filtrado avanzado con ordenación por score o fecha y paginación.
- Reporte de productividad con totales, promedio de lead time y desglose por semana.

Propósito: apoyar al usuario en decidir qué hacer después, organizar su tiempo evitando solapes y medir su productividad. 
Alcance: API y lógica de negocio; persistencia en memoria (simple) pensada para pruebas y demostración.

## Arquitectura
- Capa de Modelos (Pydantic): `app/models.py` define `Task`, DTOs y respuestas tipadas.
- Capa de Repositorio: `app/repository.py` implementa `InMemoryTaskRepository` para almacenamiento en memoria.
- Capa de Servicios: `app/services.py` encapsula la lógica de negocio (score, conflictos, búsqueda, reportes).
- Capa de API: `app/api.py` expone endpoints FastAPI y compone el servicio con el repositorio.
- Pruebas: `tests/` contiene pruebas unitarias e integración (TDD).

Diagrama (lógico):
Cliente -> API (FastAPI) -> Servicio (TaskService) -> Repositorio (InMemory) -> Modelos (Pydantic)

### Tecnologías y justificación
- Python 3.13: rapidez de desarrollo y ecosistema de pruebas maduro.
- FastAPI: rendimiento y tipado; integra bien con Pydantic y TestClient.
- Pydantic: validación de datos robusta y serialización.
- pytest: sintaxis simple y potente para TDD.

Estas herramientas permiten implementar reglas de negocio y endpoints de manera concisa, con tipado y validación, posibilitando un ciclo TDD ágil.

## Metodología: TDD
Se eligió TDD (Test-Driven Development) por:
- Enfocar el diseño en el comportamiento esperado (contratos claros).
- Reducir regresiones al refactorizar.
- Crear especificaciones vivas (tests como documentación).

### Cómo se implementó
1. Se escribieron pruebas de servicios por funcionalidad en `tests/test_services.py`.
2. Se ejecutaron tests (rojo) y se implementó la mínima lógica en `app/services.py` y `app/repository.py`.
3. Se iteró hasta verde, y luego se agregaron pruebas de API en `tests/test_api.py`.

### Herramientas empleadas
- pytest para ejecución de tests.
- FastAPI TestClient para pruebas HTTP sin servidor real.
- Pydantic para validar inputs/outputs.

## Endpoints principales
- POST `/tasks`: crea tarea (usado como setup en pruebas).
- GET `/tasks/recommendation`: devuelve la siguiente tarea recomendada o `null`.
- POST `/schedule/conflicts`: detecta solapes y sugiere nueva franja.
- GET `/tasks/search`: búsqueda y paginación por etiquetas, ordenación.
- GET `/reports/productivity`: KPIs de productividad.

## Decisiones y límites
- Persistencia en memoria para simplificar pruebas; se puede reemplazar por DB (inyectar repo).
- Score sencillo para urgencia; puede evolucionar a heurísticas más ricas o ML.
- Manejo de zonas horarias: se intenta usar UTC internamente para cálculos.
