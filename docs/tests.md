# Pruebas de reglas de negocio

Desde backend ejecutar `python -m pytest --cov=services --cov-fail-under=70 --cov-report=term-missing`. El mismo umbral se aplica en CI. Los casos de esta tabla están en tests/api.

| Regla | Comportamiento | Archivo y prueba |
|---|---|---|
| RN-01 | Herramienta propia | test_alquileres.py · test_rechaza_solicitud |
| RN-02 | Visible, activa y propietario habilitado | test_alquileres.py · test_rechaza_solicitud |
| RN-03 | Fechas válidas y máximo de 30 días | test_alquileres.py · test_rechaza_solicitud |
| RN-04 | Extremos inclusivos | test_alquileres.py · test_superposicion_inclusiva |
| RN-05 | Días, depósito y precio al solicitar | test_alquileres.py · test_solicitud_y_detalle |
| RN-06 | Rechazo automático al confirmar | test_transiciones.py · test_confirmar_y_entregar |
| RN-07 | Depósito, atraso y deuda | test_transiciones.py · test_devolucion |
| RN-08 | Cancelación según estado | test_transiciones.py · test_estados_invalidos y test_otras_transiciones |
| RN-09 | Alquiler finalizado, una vez por parte | test_calificaciones.py · test_solo_se_califica_un_alquiler_finalizado y test_calificar_dos_veces_devuelve_409 |
| RN-10 | Restricción de usuario y suspensión | test_administracion.py · test_suspension_y_reactivacion; test_alquileres.py · test_permisos_solicitar; test_herramientas.py · test_propietario_pendiente_devuelve_403 |
| RN-11 | Pausa con alquiler activo | test_disponibilidad.py · test_rn11_bloquea_pausar_con_alquiler_activo |

## Propiedad de recursos

| Operación | Prueba que verifica el 403 con un recurso ajeno |
|---|---|
| Editar herramienta | test_herramientas.py · test_otro_propietario_no_edita_devuelve_403 |
| Consultar historial de herramienta | test_historial.py · test_historial_de_una_herramienta_solo_para_su_duenio |
| Ver detalle de alquiler y cancelar como cliente | test_alquileres.py · test_solicitud_y_detalle |
| Confirmar, rechazar o entregar | test_transiciones.py · test_propiedad_y_conflicto |
| Devolver | test_transiciones.py · test_devolucion |
| Calificar | test_calificaciones.py · test_quien_no_es_parte_no_califica |
