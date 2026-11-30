# Funcionamiento de pantallas

GitHub y extensiones Mermaid de VS Code pueden representar este diagrama. También puedes copiar el bloque a una herramienta compatible para exportarlo como imagen e incorporarlo al reporte.

```mermaid
flowchart TD
    L["Acceso: usuario y contraseña"] --> V{"¿Credenciales válidas?"}
    V -->|No| E["Mostrar error"]
    E --> L
    V -->|Sí| I["Inicio: resumen de tienda"]
    I --> P["Productos: buscar y filtrar"]
    I --> S["Nueva venta: elegir artículos"]
    I --> M["Mercancía: registrar movimiento"]
    I --> H["Historial: filtrar y consultar"]
    I --> C["Mi cuenta"]
    P --> D["Detalle: existencias y proveedor"]
    P -->|Dueño| F["Crear o editar producto"]
    S --> Q["Ingresar cantidades y efectivo"]
    Q --> A{"¿Datos y existencias válidos?"}
    A -->|No| Q
    A -->|Sí| T["Guardar venta y descontar stock"]
    T --> R["Ticket: consultar o imprimir"]
    T --> H
    M --> N["Seleccionar producto, cantidad y motivo"]
    N --> B["Validar permiso y stock"]
    B --> H
    C --> K["Cambiar contraseña propia"]
    C -->|Dueño| U["Crear empleado"]
    H --> R
```

La navegación principal está disponible en todas las pantallas; se puede volver a Inicio sin cerrar sesión. El formulario de producto y el ticket se abren como ventanas de diálogo.

## Flujo de información

```mermaid
flowchart LR
    PC["Computadora: navegador"] --> API["Servidor Python: sesiones y API"]
    MOV["Celular: navegador"] --> API
    API --> RULES["Reglas y transacciones"]
    RULES --> DB[("SQLite compartido")]
    DB --> RULES
    RULES --> API
```

Entradas: datos del producto, cantidades, referencia de compra, efectivo y credenciales. Salidas: catálogo actualizado, tickets, historial y alertas de stock mínimo. La interfaz nunca modifica la base directamente.
