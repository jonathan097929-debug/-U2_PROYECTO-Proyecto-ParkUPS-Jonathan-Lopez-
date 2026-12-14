# ParkUPS - Entregable 2: Comunicación con Sockets TCP y UDP

Este proyecto implementa la capa de comunicación del sistema distribuido **ParkUPS** para la asignatura de Sistemas Distribuidos (E-CT-ICO-160). Utiliza únicamente la librería estándar de Python 3.10+ para establecer comunicación mediante sockets puros TCP y UDP, sin el uso de frameworks externos.

## Arquitectura de Comunicación

*   **Garita -> Central (Eventos):** TCP (Garantiza entrega y orden de los eventos de entrada/salida. Ningún evento puede perderse).
*   **Administrador -> Central (Operaciones):** TCP (Modelo solicitud-respuesta que requiere confirmación confiable).
*   **Garita -> Central (Latidos):** UDP (Mensajes periódicos livianos. Si se pierde uno, el siguiente lo reemplaza).
*   **Central -> Panel (Ocupación):** UDP (Envío push frecuente a múltiples paneles. Importa el dato más reciente, no cada mensaje).

## Requisitos Previos

*   Python 3.10 o superior.
*   No se requieren librerías externas. Se utilizan únicamente los módulos de la biblioteca estándar: `socket`, `threading`, `json`, `struct`, `argparse`, `time` y `random`.

## Estructura del Proyecto

```text
parkups/
├── central/     # Servidor TCP (garitas y admin) + UDP (latidos y paneles)
├── garita/      # Simulador de garita
├── panel/       # Cliente UDP de ocupación
├── admin/       # Cliente TCP de administración
├── comun/       # Funciones del protocolo (enviar/recibir mensajes)
└── README.md