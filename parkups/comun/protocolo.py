import json
import socket

def enviar_tcp(sock, mensaje_dict):
    """Envía un diccionario como JSON terminado en salto de línea."""
    try:
        mensaje = json.dumps(mensaje_dict) + "\n"
        sock.sendall(mensaje.encode('utf-8'))
    except Exception as e:
        print(f"[Error] Al enviar TCP: {e}")

def recibir_tcp(sock):
    buffer = ""
    try:
        while True:
            data = sock.recv(1024).decode('utf-8')
            if not data:
                return None # Conexión cerrada
            buffer += data
            if "\n" in buffer:
                linea, resto = buffer.split("\n", 1)
                buffer = resto
                return json.loads(linea)
    except (ConnectionResetError, BrokenPipeError, OSError):
        return None # Retorna None si la conexión se rompe
    except Exception as e:
        print(f"[Error] Al recibir TCP: {e}")
        return None

def enviar_udp(sock, mensaje_dict, direccion):
    """Envía un JSON por UDP."""
    try:
        mensaje = json.dumps(mensaje_dict)
        sock.sendto(mensaje.encode('utf-8'), direccion)
    except Exception as e:
        print(f"[Error] Al enviar UDP: {e}")