import socket


def main():
    try:
        cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        cliente.connect(("127.0.0.1", 5000))
        print("Conectado al servidor en 127.0.0.1:5000")
    except Exception as e:
        print(f"Error al conectar con el servidor: {e}")
        return

    while True:
        mensaje = input("Escribí tu mensaje (o 'éxito' para salir): ")

        if mensaje.lower() == "éxito":
            print("Cerrando conexión...")
            cliente.close()
            break

        try:
            cliente.send(mensaje.encode("utf-8"))
            respuesta = cliente.recv(1024).decode("utf-8")
            print(f"Respuesta del servidor: {respuesta}")
        except Exception as e:
            print(f"Error al enviar/recibir datos: {e}")
            cliente.close()
            break


if __name__ == "__main__":
    main()
