import socket
import sys, os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from comun.protocolo import enviar_tcp, recibir_tcp

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Uso: python admin.py <host> <puerto_tcp>")
        sys.exit(1)
    
    host = sys.argv[1]
    port = int(sys.argv[2])
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.connect((host, port))
        print(f"Conectado al Servidor Central en {host}:{port}")
        print("Comandos: CONSULTAR [zona], CAPACIDAD zona n, BLOQUEAR zona, DESBLOQUEAR zona, HISTORIAL n\n")
        
        while True:
            comando = input("Admin> ").strip().upper().split()
            if not comando: continue
            
            cmd = comando[0]
            args = comando[1:]
            
            msg = {"tipo": "ADMIN_CMD", "cmd": cmd, "args": args}
            enviar_tcp(sock, msg)
            
            respuesta = recibir_tcp(sock)
            print(f"Servidor: {respuesta}\n")
            
    except ConnectionRefusedError:
        print("Error: Servidor no disponible.")
    except KeyboardInterrupt:
        print("\nCerrando admin...")
        sock.close()