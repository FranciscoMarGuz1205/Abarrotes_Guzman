# Uso de inteligencia artificial

Herramienta: ChatGPT. Primera versión preparada el 30 de noviembre de 2026.

## Requisitos proporcionados

El alumno eligió control de inventario para una abarrotera independiente, uso por dueño y empleados, productos por pieza y a granel, registro de ventas y acceso desde computadora y celular. Solicitó una carpeta con el código para VS Code. El nombre del negocio no estaba definido; se propuso Abarrotes Guzmán como nombre provisional.

## Decisiones de implementación

- Servidor Python y base SQLite para que ambos dispositivos consulten datos compartidos en una red local.
- Interfaz HTML/CSS/JavaScript sin instalación de paquetes frontend.
- Roles dueño y empleado, catálogo, ventas, entradas, bajas e historial.
- Dinero en centavos y cantidades en milésimas para evitar redondeos acumulativos de almacenamiento.
- Datos ficticios incluidos, sin depender de una API de terceros ni realizar pagos reales.

## Iteraciones realizadas

Se generó la primera estructura, se implementaron reglas y formularios y se ejecutaron pruebas automatizadas. Las pruebas detectaron una cantidad incorrecta de parámetros SQL en los registros de movimientos; se corrigió antes de empaquetar. Se comprobó que una venta rechazada no alterara el inventario y que dos ventas simultáneas no consumieran la misma existencia.

## Revisión que corresponde al alumno

Ejecutar y recorrer cada pantalla, contrastar el funcionamiento con la consigna, documentar sus propias modificaciones con commits reales y preparar capturas, conclusión personal y video. No se ha creado evidencia de colaboración, commits o uso de dispositivos que no haya ocurrido.
