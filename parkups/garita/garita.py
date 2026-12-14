import socket
import threading
import time
import random
import argparse
import string
import sys, os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from comun.protocolo import enviar_tcp, recibir_tcp, enviar_udp

def generar_placa():
    letras = ''.join(random.choices(string.ascii_uppercase, k=3))
    numeros = ''.join(random.choices(string.digits, k=4))
    return f"{letras}-{numeros}"

def hilo_latidos(host, port_udp, garita_id):
    """Envía latidos cada 2 segundos por UDP."""
    udp_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    while True:
        msg = {"tipo": "LATIDO", "garita": garita_id}
        enviar_udp(udp_sock, msg, (host, port_udp))
        time.sleep(2)

def conectar_tcp(host, port):
    """Intenta conectarse con reintentos (3 intentos)."""
    for intento in range(1, 4):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((host, port))
            print(f"[TCP] Conectado al servidor en {host}:{port}")
            return sock
        except ConnectionRefusedError:
            print(f"[TCP] Servidor no disponible. Reintento {intento}/3 en {intento*2}s...")
            time.sleep(intento * 2)
    print("[TCP] No se pudo conectar al servidor. Saliendo.")
    sys.exit(1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Simulador de Garita ParkUPS")
    parser.add_argument("--host", required=True)
    parser.add_argument("--port-tcp", type=int, default=8080)
    parser.add_argument("--port-udp", type=int, default=8081)
    parser.add_argument("--garita", required=True, help="ID de la garita (ej. G-A1)")
    parser.add_argument("--zona", required=True, choices=["A", "B", "C"])
    parser.add_argument("--tasa", type=int, default=10, help="Eventos por minuto")
    args = parser.parse_args()

    # Iniciar latidos en segundo plano
    threading.Thread(target=hilo_latidos, args=(args.host, args.port_udp, args.garita), daemon=True).start()

    # Conexión TCP
    tcp_sock = conectar_tcp(args.host, args.port_tcp)
    
    # Estado local para coherencia (no sacar carro si no ha entrado)
    carros_dentro = 0 
    intervalo = 60.0 / args.tasa

    try:
        while True: # Bucle principal de la garita
            time.sleep(intervalo)
            
            # Lógica coherente
            if carros_dentro == 0:
                mov = "ENTRADA"
            elif carros_dentro >= 5:
                mov = "SALIDA"
            else:
                mov = random.choice(["ENTRADA", "SALIDA"])

            placa = generar_placa()
            msg = {
                "tipo": "EVENTO",
                "garita": args.garita,
                "zona": args.zona,
                "mov": mov,
                "placa": placa,
                "ts": time.strftime("%Y-%m-%dT%H:%M:%S")
            }
            
            try:
                # Intentamos enviar y recibir
                enviar_tcp(tcp_sock, msg)
                respuesta = recibir_tcp(tcp_sock)
                
                if respuesta is None:
                    raise ConnectionResetError("Servidor desconectado")

                if respuesta["tipo"] == "ACK":
                    if mov == "ENTRADA": carros_dentro += 1
                    else: carros_dentro -= 1
                    print(f"[{args.garita}] {mov} {placa} -> ACEPTADO")
                elif respuesta["tipo"] == "NACK":
                    print(f"[{args.garita}] {mov} {placa} -> RECHAZADO: {respuesta['motivo']}")
                    
            except (ConnectionResetError, BrokenPipeError, OSError):
                # Si falla el envío/recepción, atrapamos el error AQUÍ DENTRO
                print("\n[TCP] Servidor caído o desconectado. Iniciando reintentos...")
                try:
                    tcp_sock.close() # Cerramos el socket viejo
                except:
                    pass
                # Llamamos a la función que tiene los 3 reintentos
                tcp_sock = conectar_tcp(args.host, args.port_tcp)
                # Al salir del except, el while True vuelve a empezar y reintenta enviar

    except KeyboardInterrupt:
        print("\nCerrando garita...")
        if tcp_sock:
            tcp_sock.close()




        