# Abarrotes Guzmán — demostración para Vercel

Proyecto final individual de Francisco Mares Guzmán (220580844), CUCEI, Universidad de Guadalajara. Materia: Desarrollo de Aplicaciones Web en la Nube y Móviles. Profesor: Zeus Emanuel Gutiérrez Cobián. Calendario 2026 B.

## Descripción
Simulación de inventario y ventas de una abarrotera independiente, con productos por pieza y a granel. Flavio Guzmán es el dueño de referencia del negocio; no es un integrante del proyecto. Los productos, precios y movimientos iniciales son ficticios.

Esta versión estática funciona con HTML, CSS, JavaScript y localStorage. No necesita Python, servidor de API, cuenta de base de datos ni claves de servicios. Se desarrolló con apoyo de IA para adaptar la interfaz, implementar el almacenamiento local y comprobar las operaciones.

## Funcionalidades
- Selección de perfil de dueño o empleado, sin contraseñas.
- Resumen de ventas, productos activos, inventario y alertas de reposición.
- Catálogo: consulta y búsqueda; alta, edición y archivo con perfil de dueño.
- Productos por pieza (cantidades enteras) o kg (hasta tres decimales).
- Entradas de mercancía, merma y consumo, según el perfil simulado.
- Carrito de venta, validación de existencias, efectivo recibido y cambio.
- Ticket imprimible y consulta de historial.
- Diseño adaptable a computadora y celular.
- Restablecimiento de datos de ejemplo desde Mi cuenta o la entrada.

## Alcance de la simulación
Los perfiles representan permisos de interfaz; no son autenticación ni seguridad real. No ingresar datos sensibles. Los registros se guardan en el navegador para este dominio. No se comparten entre dispositivos, perfiles de navegador o dominios. Al borrar datos del sitio se pierde la información. No hay cobros bancarios, facturación fiscal ni conexión con el negocio. El botón de restablecimiento elimina los registros locales de esta demo y recupera los ejemplos iniciales; pide confirmación.

La aplicación original de Python y SQLite puede mantenerse en la raíz del repositorio. La carpeta demo es independiente y no migra su base de datos.

## Publicar en Vercel
1. Copiar esta carpeta demo a la raíz del repositorio Abarrotes_Guzman, junto a server.py. Evitar demo/demo.
2. En la terminal de VS Code, situada en la raíz del repositorio:

```bash
git add demo
git commit -m "feat: agrega demo estatica de inventario para Vercel"
git push origin main
```

3. En Vercel, crear un proyecto e importar FranciscoMarGuz1205/Abarrotes_Guzman.
4. Elegir Root Directory: demo. Framework Preset: Other.
5. No añadir variables de entorno. La configuración vercel.json incluida deja los comandos de instalación y construcción vacíos y sirve el directorio actual (.).
6. Pulsar Deploy y abrir el enlace resultante.

Si ya existe un proyecto de Vercel configurado para Python, crear uno nuevo para esta demo con otro nombre evita heredar ajustes antiguos. El repositorio puede ser el mismo. No seleccionar la raíz completa del repositorio ni un directorio de salida static.

Referencia oficial: https://vercel.com/docs/builds/configure-a-build

## Ejecución local opcional
Abrir solamente la carpeta demo como carpeta de trabajo de VS Code y usar Live Server con index.html. La raíz del servidor debe ser demo, porque las rutas de recursos parten de /. No abrir index.html mediante doble clic como archivo local.

## Pruebas
Con Node.js instalado, desde la carpeta demo:

```bash
node --test tests/demo.test.cjs
```

Nueve pruebas comprueban persistencia, cantidades inválidas, falta de existencias o efectivo, permisos simulados, catálogo, tickets, reinicio, errores de almacenamiento y venta del último inventario. También se comprobó en navegador una venta de 0.250 kg de arroz por $8.00 con $10.00 recibidos, $2.00 de cambio y persistencia tras recargar.

Para evidenciar el proyecto, tomar capturas de esta versión publicada. Las capturas de la versión Python anterior muestran almacenamiento compartido en servidor y no describen esta demo local.

## Flujo de pantallas
```mermaid
flowchart TD
  A[Selección de perfil] --> B[Inicio]
  B --> C[Productos]
  B --> D[Nueva venta]
  B --> E[Mercancía]
  D --> F[Ticket]
  E --> G[Historial]
  F --> G
  B --> H[Mi cuenta]
  H --> A
  C --> I[Datos en este navegador]
  D --> I
  E --> I
```

## Conclusión técnica
La demostración permite recorrer las operaciones de inventario y ventas sin infraestructura adicional. El almacenamiento local simplifica la presentación académica, pero no sustituye un sistema multiusuario con autenticación, servidor y base de datos compartida. La reflexión personal del estudiante debe redactarse a partir de su experiencia al desarrollar y probar el proyecto.
