# Plan de Pruebas (ágil) y Cronograma simulado

Fecha de inicio: 2025-10-25
Duración estimada: 7 días (simulación)

## Objetivos
- Asegurar que las 4 funcionalidades clave funcionen de extremo a extremo.
- Guiar el desarrollo con TDD, manteniendo feedback rápido.
- Cubrir casos felices y bordes razonables.

## Alcance de pruebas
- Nivel Unidad (servicios):
  - Recomendación de siguiente tarea por score (prioridad + urgencia).
  - Detección de conflictos de agenda y sugerencia de nueva franja.
  - Búsqueda/filtrado con ordenación y paginación.
  - Reporte de productividad (totales, promedio lead time, por semana).
- Nivel Integración (API):
  - Endpoints clave responden con formatos y códigos esperados.
  - Validación básica de parámetros y serialización.

## Criterios de aceptación
- Todos los tests unitarios y de API pasan (verde) en CI local.
- Cobertura básica de paths críticos (>80% en servicios; estimativa si se usa pytest-cov).
- Entradas inválidas relevantes devuelven errores de validación de Pydantic (cuando aplique).

## Estrategia (TDD)
1. Escribir tests de servicios por cada funcionalidad.
2. Implementar mínima lógica para que los tests compilen y fallen.
3. Implementar hasta verde.
4. Refactor seguro manteniendo verde.
5. Añadir tests de API para verificación de contrato HTTP.

## Matriz de pruebas (resumen)
- Recomendación:
  - [U] Priorización por urgencia vs prioridad.
  - [U] Ignora tareas completadas.
  - [I] GET /tasks/recommendation retorna 200 y Task o null.
- Conflictos:
  - [U] Detecta solapes y sugiere nueva franja al final del último conflicto.
  - [I] POST /schedule/conflicts devuelve conteo y sugerencia opcional.
- Búsqueda:
  - [U] Filtra por etiquetas, ordena por score y pagina resultados.
  - [I] GET /tasks/search acepta params y devuelve estructura PagedResult.
- Reportes:
  - [U] Calcula totales, promedio lead time y desglose por semana.
  - [I] GET /reports/productivity entrega KPI básicos.

## Cronograma simulado (Gantt aproximado)

| Día | Actividad | Entregable |
|-----|-----------|------------|
| 1 | Definición de alcance y setup del entorno | Backlog + entorno Python listo |
| 2 | TDD: tests servicios recomendación + implementación | test_services.py (parte 1) en verde |
| 3 | TDD: conflictos + sugerencia | test_services.py (parte 2) en verde |
| 4 | TDD: búsqueda avanzada + paginación | test_services.py (parte 3) en verde |
| 5 | TDD: reportes productividad | test_services.py (parte 4) en verde |
| 6 | Tests de API e integración + ajustes | test_api.py en verde |
| 7 | Documentación técnica + README | docs/*.md + README.md |

## Herramientas
- pytest para TDD y ejecución de suites.
- FastAPI TestClient para pruebas de integración HTTP.
- Pydantic para validación.

## Gestión de riesgos
- Cambios en el modelo de datos: mitigado con tests que describen el contrato.
- Tiempos/zonas horarias: se prefiere timezone-aware (UTC) en cálculos internos.
- Complejidad: funcionalidades acotadas con reglas simples y verificables.
