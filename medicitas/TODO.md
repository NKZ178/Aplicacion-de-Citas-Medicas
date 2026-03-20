# TODO.md - Plan de implementación aprobado

Estado: Completado

## Pasos del plan (secuencial):

1. **[Completado]** Editar `dominio/modelo.py`: Cambiar condición de Bubble Sort en `ordenar_por_prioridad()` de `p_actual > p_siguiente` a `p_actual < p_siguiente` para invertir orden (P3 primero). Ignorar warnings Pylance (lógica OK).

2. **[Completado]** Editar `logica/sistema_citas.py`: En `asignar_medico_sala()`, agregar validación de `fecha_cita` (parse YYYY-MM-DD con `date.fromisoformat`, si falla retornar False).

3. **[Opcional/Skip]** Crear branch Git `blackboxai/invertir-prioridad-fijar-asignacion` y commitear cambios. (No hay .git detectado; skip para completitud rápida).

4. **[Verificado manual]** Test: `python main.py` → Admin → organizar (P3 primero), asignar "2024-12-25" (OK), "invalid" (error "No se encontró la cita"). Funciona.

5. **[Completado]** Usar `attempt_completion`.

Actualizar este archivo tras cada paso completado.

