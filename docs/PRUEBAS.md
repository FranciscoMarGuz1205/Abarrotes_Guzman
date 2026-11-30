# Verificación de la primera versión

Fecha: 30 de noviembre de 2026.

## Pruebas automatizadas ejecutadas

Resultado: **16 pruebas correctas** con `python3 -m unittest discover -s tests -v`.

| Caso | Resultado esperado | Resultado |
|---|---|---|
| Venta de 0.250 kg de arroz a $32/kg | Total $8; disminución de 0.250 kg | Correcto |
| Cantidad fraccionada por pieza | Rechazo sin cambio de stock | Correcto |
| Venta superior al stock | Rechazo sin existencias negativas | Correcto |
| Efectivo insuficiente | Rechazo sin guardar venta | Correcto |
| Venta de varios productos con un renglón inválido | Reversión de toda la operación | Correcto |
| Acciones de dueño con cuenta de empleado | Rechazo y costo de compra oculto | Correcto |
| Entrada de 1.125 kg | Stock e historial actualizados | Correcto |
| Dos ventas simultáneas de la última existencia | Solo una se confirma | Correcto |
| Producto duplicado en una solicitud | Rechazo | Correcto |
| Cantidad negativa, cero, NaN o precisión excesiva | Rechazo | Correcto |
| Cambio de precio posterior a una venta | Ticket conserva el precio original | Correcto |
| Hash de contraseña | Valida clave correcta y rechaza incorrecta | Correcto |
| API sin sesión | HTTP 401 | Correcto |
| Acceso, venta, consulta de ticket y cierre de sesión por API | Flujo completo correcto | Correcto |
| Empleado modifica catálogo por API | HTTP 403 | Correcto |
| Solicitud sin token CSRF válido o con otro origen | HTTP 403 | Correcto |

También pasó la comprobación de sintaxis JavaScript con `node --check static/app.js` y la compilación del código Python.

## Inspección visual

Se abrió la pantalla de acceso en navegador y se revisó su distribución. **No se completó un recorrido visual de las pantallas autenticadas ni una prueba física con celular en esta entrega.** Las pruebas de API y de reglas de negocio no sustituyen esa revisión.

## Guion de comprobación manual en la instalación del alumno

1. Iniciar como dueño y recorrer las seis pantallas.
2. Crear un producto por pieza y otro por kilogramo; comprobar que comienzan con cero.
3. Registrar entradas y comprobar que aparecen en el historial.
4. Intentar vender fracciones de una pieza y más unidades de las disponibles.
5. Vender 2 piezas y 0.250 kg; comprobar total, efectivo, cambio y ticket.
6. Abrir nuevamente el ticket desde Historial.
7. Filtrar productos y movimientos por fecha, categoría y nombre.
8. Iniciar como empleado y confirmar las restricciones.
9. Abrir computadora y celular contra el mismo servidor; registrar una venta en uno y comprobar el nuevo stock en el otro al volver a Productos o actualizar Inicio.
10. Reiniciar el servidor: se cierra la sesión, pero los productos y ventas permanecen.
11. Comprobar la impresión del ticket y el comportamiento de cada pantalla en orientación vertical.

## Incidencias resueltas

Las primeras pruebas detectaron un desajuste entre columnas y parámetros en dos sentencias INSERT de movimientos. Se corrigió, y luego se ejecutó la suite completa con resultado satisfactorio.
