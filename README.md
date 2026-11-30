# Abarrotes Guzmán

**Nombre provisional.** Aplicación de inventario y registro de ventas para una abarrotera independiente, cuyo dueño de referencia es Flavio Guzmán. Los productos, proveedores y precios incluidos son ficticios para demostración.

## Descripción y objetivo

Centralizar productos por pieza y a granel, entradas, ventas y bajas en una base de datos compartida. El dueño y sus empleados pueden conectarse desde computadora y celular a **un mismo servidor**. El sistema evita existencias negativas y conserva un historial atribuible a cada usuario.

## Autor y datos académicos

- Francisco Mares Guzmán · código 220580844.
- Materia: Desarrollo de Aplicaciones Web en la Nube y Móviles.
- Profesor: Zeus Emanuel Gutiérrez Cobián.
- Universidad de Guadalajara · CUCEI · calendario 2026 B.
- Proyecto propuesto como individual por el alumno. La consigna pide participación colaborativa; la autorización de modalidad individual debe confirmarse con el profesor. No se ha creado un historial de colaboración ficticio.
- Flavio Guzmán es el dueño de referencia del negocio, no un integrante académico.

## Inicio rápido en VS Code (Windows)

1. Instala Python **3.10 o superior** si no lo tienes y habilita su acceso desde terminal.
2. Descomprime el ZIP. En VS Code abre **Archivo > Abrir carpeta > abarrotes-guzman** (la carpeta que contiene `server.py`).
3. Abre **Terminal > Nueva terminal** y ejecuta:

```powershell
py -3 server.py
```

4. Entra desde tu navegador a **http://localhost:8000**.

Si el comando `py` no está disponible y `python --version` muestra Python 3.10 o superior, usa `python server.py`. En macOS/Linux: `python3 server.py`.

**No necesitas `pip install`, Node ni npm para ejecutar la aplicación.** Todo el servidor utiliza la biblioteca estándar de Python. `package.json` solo proporciona un comando opcional de vista previa de desarrollo para entornos POSIX. No uses Live Server ni abras `index.html` con doble clic: la aplicación necesita su API de Python.

### Cuentas iniciales de demostración

| Rol | Usuario | Contraseña inicial |
|---|---|---|
| Dueño | `flavio` | `Flavio2026!` |
| Empleado | `empleado` | `Empleado2026!` |

Estas cuentas se crean **solo al iniciar una base vacía**. Son públicas y sirven para esta demostración local. En Mi cuenta puedes cambiar sus contraseñas y, como dueño, crear cuentas individuales de empleado. No utilices contraseñas personales en las cuentas de prueba.

La base se genera automáticamente en `data/inventario.sqlite3`, con diez productos y sus movimientos iniciales. El ZIP no contiene ventas, usuarios adicionales o contraseñas de pruebas posteriores.

## Computadora y celular con los mismos datos

1. Conecta ambos equipos a la misma red Wi-Fi de confianza.
2. En VS Code inicia el servidor así:

```powershell
py -3 server.py --host 0.0.0.0
```

3. En otra terminal de Windows ejecuta `ipconfig` y localiza la **Dirección IPv4** del adaptador Wi-Fi conectado. Ejemplo: `192.168.1.20`.
4. En el celular abre `http://192.168.1.20:8000`, sustituyendo esa dirección por la de tu computadora.
5. La computadora también puede entrar a `http://localhost:8000`. Cada navegador puede iniciar sesión con una cuenta diferente.

Si Windows pide permiso de red para Python, habilítalo únicamente para la red privada que usarás. La computadora debe permanecer encendida, con el servidor ejecutándose y sin suspensión. Redes de invitados o redes escolares pueden impedir la comunicación entre dispositivos. `0.0.0.0` es una dirección de escucha, **no** se escribe en el navegador. `localhost` en el celular apunta al teléfono, no a la computadora.

También puedes ejecutar `iniciar_windows.bat` o `sh iniciar_local.sh`; ambos habilitan el acceso por red local.

Esta entrega **no está publicada en Internet**. Para acceder desde redes diferentes hace falta un despliegue posterior con HTTPS, un servidor apropiado y almacenamiento persistente. No se puede subir esta aplicación completa a Vercel como si solo fueran archivos estáticos: el servidor Python y SQLite deben estar alojados y configurados para ese entorno. No abras puertos del router para exponer este servidor de demostración.

## Funcionalidades y pantallas

1. **Inicio:** resumen de ventas del día, catálogo activo, alertas por mínimo y actividad reciente. El dueño ve el valor estimado al costo. El resumen se actualiza cada 15 segundos mientras está visible.
2. **Productos:** búsqueda por nombre/código, filtros por categoría y existencia, detalle, creación y edición por el dueño. El archivado requiere existencia cero y conserva el historial.
3. **Nueva venta:** selección de productos, cantidades enteras o fraccionadas, total, efectivo, cambio y ticket imprimible. El ticket se puede guardar como PDF con el diálogo de impresión del navegador.
4. **Mercancía:** entradas con referencia de compra. El dueño también puede registrar merma y consumo interno.
5. **Historial:** filtros por texto, fecha local y tipo; usuario, cantidad y existencia posterior. Listado de ventas y reapertura de tickets.
6. **Mi cuenta:** cambio de contraseña. El dueño puede crear cuentas de empleados.

### Permisos

| Acción | Dueño | Empleado |
|---|---|---|
| Consultar productos y existencias | Sí | Sí |
| Consultar costo de compra | Sí | No |
| Crear/editar/archivar productos | Sí | No |
| Registrar entradas | Sí | Sí |
| Registrar ventas y ver tickets | Sí | Sí |
| Registrar merma/consumo | Sí | No |
| Consultar historial compartido | Sí | Sí |
| Crear empleados | Sí | No |
| Cambiar contraseña propia | Sí | Sí |

## Reglas y alcance

- Cantidades almacenadas como enteros en milésimas: 250 g = 0.250 kg; máximo tres decimales.
- Productos por pieza: solo cantidades enteras.
- Importes almacenados en centavos; redondeo de cada renglón a centavos antes de sumar.
- Precios y disponibilidad se validan en el servidor. Los precios de una venta ya registrada se conservan aunque cambie el catálogo.
- Una venta se guarda completamente o no se guarda. Las ventas concurrentes no pueden vender la misma existencia final dos veces.
- Los productos nuevos comienzan con cero existencias: registra su mercancía en Entradas.
- Sin procesamiento de tarjetas, sin cobros bancarios, sin facturación fiscal y sin conexión con SAT.
- Sin API externa; la API propia comunica la interfaz con SQLite. No se necesita Internet para usarlo dentro de la red local una vez instalado Python.
- La caducidad es una referencia general por producto; no hay lotes, alertas por caducidad ni gestión de múltiples vencimientos. Los proveedores son un campo de texto, no un módulo de cuentas por pagar.
- No hay devolución/cancelación de ventas ni edición del historial en esta versión.
- Las pantallas cargan los últimos 1000 movimientos y 1000 ventas. El resumen diario se calcula sobre esas ventas cargadas; para más de 1000 ventas diarias debe ampliarse a consultas agregadas del servidor. La base conserva todos los registros.
- El carrito está en memoria y se pierde al recargar/cerrar la pestaña; las ventas confirmadas permanecen en SQLite.
- La sesión dura 8 horas y se pierde al reiniciar el servidor; los datos comerciales permanecen.
- No es un sistema comercial auditado. El servidor HTTP estándar se utiliza para aprendizaje y demostración en una red confiable.

## Tecnologías

- HTML5 y CSS adaptable a pantallas pequeñas.
- JavaScript sin framework en el navegador.
- Python 3.10+ y `http.server` para la API local.
- SQLite para almacenamiento compartido y transacciones.
- PBKDF2-HMAC-SHA256 con sal aleatoria para contraseñas, sesiones en cookies HttpOnly/SameSite y token CSRF para modificaciones.
- Pruebas automatizadas con `unittest`, sin dependencias adicionales.

## Estructura

```text
abarrotes-guzman/
  server.py                 # Servidor, rutas HTTP, sesiones y autorización de solicitudes
  backend/
    db.py                   # Esquema SQLite, usuarios y datos iniciales
    service.py              # Reglas de productos, movimientos y ventas
  static/
    index.html              # Acceso y contenedor de la aplicación
    app.js                  # Pantallas, formularios y comunicación con API
    style.css               # Diseño y adaptación a móvil
  tests/
    test_inventory.py       # Pruebas de operaciones y concurrencia
    test_http.py            # Pruebas de API, sesiones y permisos
  docs/
    DIAGRAMA.md             # Diagrama de navegación y datos
    PRUEBAS.md              # Resultados técnicos y guion de revisión manual
    ENTREGA.md              # Evidencias pendientes y guion de video
    USO_IA.md               # Registro del apoyo de IA
  .vscode/launch.json        # Opciones de depuración con la extensión Python
  iniciar_windows.bat
  iniciar_local.sh
  data/                     # Se crea al ejecutar; no subir a GitHub
```

## Pruebas

Desde la carpeta raíz:

```powershell
py -3 -m unittest discover -s tests -v
```

En macOS/Linux usa `python3 -m unittest discover -s tests -v`. Las pruebas crean bases temporales y no modifican la base de la aplicación. Ver `docs/PRUEBAS.md`.

## Respaldos

Detén el servidor con Ctrl+C y copia `data/inventario.sqlite3` a una ubicación de respaldo. Para restaurar, detén el servidor y sustituye ese archivo por la copia. La base contiene contraseñas cifradas mediante hash y movimientos del negocio; no debe subirse al repositorio público. No elimines la base para resolver problemas sin conservar antes un respaldo.

## GitHub, IA y evidencias

Se utilizó ChatGPT para definir la arquitectura, generar código, implementar validaciones, proponer pruebas y documentar. Ver `docs/USO_IA.md` y `docs/DIAGRAMA.md`.

El repositorio y el despliegue todavía no se han creado como parte de esta entrega. Sube el código completo a tu propio repositorio y registra cambios reales. La aplicación trae `.gitignore` para excluir base de datos y archivos temporales. Nunca atribuyas cambios a otras personas que no participaron.

**Capturas:** pendientes de capturar en tu instalación y añadir a `docs/capturas/`. La guía `docs/ENTREGA.md` indica las pantallas necesarias. No se incluyen capturas ficticias de un uso en celular ni conclusiones atribuidas a integrantes inexistentes.

**Conclusión del autor:** completar después de ejecutar, revisar y modificar el proyecto. Explica qué aprendiste, qué corregiste y qué parte del código puedes demostrar. Esta carpeta es una base funcional para trabajar, no el reporte ni el video final de la actividad.


## Evidencias de funcionamiento

Se probó la aplicación en computadora con la cuenta de dueño
y en un celular con la cuenta de empleado, conectados al mismo
servidor mediante la red local.

Ambos dispositivos mostraron los mismos datos: $462.00 en ventas,
11 productos activos y 3 productos por reponer. También coincidieron
los movimientos de venta de aceite vegetal de 7 y 4 piezas.

### Computadora
![Inicio como dueño](docs/capturas/inicio-computadora.png)

### Celular
![Inicio como empleado](docs/capturas/inicio-celular.jpeg)

![Actividad compartida](docs/capturas/actividad-celular.jpeg)