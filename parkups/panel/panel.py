import socket
import json
import sys, os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from comun.protocolo import enviar_udp

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Uso: python panel.py <host> <puerto_udp>")
        sys.exit(1)
    
    host = sys.argv[1]
    port = int(sys.argv[2])
    
    udp_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    # Enviar suscripción
    enviar_udp(udp_sock, {"tipo": "SUSCRIBIR"}, (host, port))
    print(f"Panel suscrito a {host}:{port}. Esperando datos...\n")

    ultimo_seq = -1
    perdidos = 0

    try:
        while True:
            data, addr = udp_sock.recvfrom(2048)
            msg = json.loads(data.decode('utf-8'))
            
            if msg["tipo"] == "ESTADO":
                seq_actual = msg["seq"]
                
                # Lógica de secuencia
                if ultimo_seq != -1:
                    if seq_actual > ultimo_seq + 1:
                        saltos = seq_actual - ultimo_seq - 1
                        perdidos += saltos
                        print(f" [!] ALERTA: {saltos} mensaje(s) perdido(s). Total perdidos: {perdidos}")
                    elif seq_actual <= ultimo_seq:
                        print(f" [!] Mensaje atrasado/duplicado (seq {seq_actual}). Descartado.")
                        continue
                
                ultimo_seq = seq_actual
                
                # Refrescar pantalla (simulado con \r o limpiando)
                print("\033[H\033[J", end="") # Limpiar consola (ANSI)
                print(f"--- PANEL DE OCUPACIÓN (Seq: {seq_actual}) ---")
                for zona, datos in msg["zonas"].items():
                    libres = datos["capacidad"] - datos["ocupados"]
                    estado = datos["estado"]
                    print(f"Zona {zona}: {datos['ocupados']}/{datos['capacidad']} (Libres: {libres}) [{estado}]")
                
                print("\nGaritas Activas:")
                for g in msg.get("garitas", []):
                    print(f" - {g}")
                print("-" * 40)
                
    except KeyboardInterrupt:
        print("\nCerrando panel...")
        udp_sock.close()