import socket
import sqlite3
import threading
from datetime import datetime

# Inicialización de la base de datos SQLite


def inicializar_db():
    try:
        conn = sqlite3.connect("chat.db", check_same_thread=False)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS mensajes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                contenido TEXT NOT NULL,
                fecha_envio TEXT NOT NULL,
                ip_cliente TEXT NOT NULL
            )
        """)
        conn.commit()
        return conn
    except sqlite3.Error as e:
        print(f"Error al acceder a la base de datos: {e}")
        return None


# Guardar mensaje en la base de datos

def guardar_mensaje(conn, contenido, ip_cliente):
    try:
        cursor = conn.cursor()
        fecha_envio = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute(
            "INSERT INTO mensajes (contenido, fecha_envio, ip_cliente) VALUES (?, ?, ?)",
            (contenido, fecha_envio, ip_cliente),
        )
        conn.commit()
        return fecha_envio
    except sqlite3.Error as e:
        print(f"Error al guardar mensaje: {e}")
        return None


# Configuración del socket TCP/IP

def inicializar_socket():
    try:
        servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        servidor.bind(("127.0.0.1", 5000))
        servidor.listen(5)
        print("Servidor escuchando en 127.0.0.1:5000")
        return servidor
    except OSError as e:
        print(f"Error al iniciar el servidor: {e}")
        return None


# Manejo de cada cliente en un hilo

def manejar_cliente(cliente_socket, cliente_direccion, conn_db, lock):
    hilo_id = threading.get_ident()
    print(
        f"Conexión establecida desde {cliente_direccion} en hilo {hilo_id}")

    try:
        while True:
            mensaje = cliente_socket.recv(1024).decode("utf-8")
            if not mensaje:
                break

            print(
                f"[Hilo {hilo_id}] Mensaje recibido de {cliente_direccion}: {mensaje}")

            with lock:
                fecha_envio = guardar_mensaje(
                    conn_db, mensaje, cliente_direccion[0])

            if fecha_envio:
                respuesta = f"[Hilo {hilo_id}] Mensaje recibido: {fecha_envio}"
            else:
                respuesta = f"[Hilo {hilo_id}] Error al guardar el mensaje"
            cliente_socket.send(respuesta.encode("utf-8"))
    except Exception as e:
        print(
            f"Error en hilo {hilo_id} con cliente {cliente_direccion}: {e}")
    finally:
        cliente_socket.close()
        print(f"Conexión cerrada con {cliente_direccion} en hilo {hilo_id}")


def main():
    conn_db = inicializar_db()
    if not conn_db:
        return

    servidor = inicializar_socket()
    if not servidor:
        return

    lock = threading.Lock()

    while True:
        cliente_socket, cliente_direccion = servidor.accept()
        hilo = threading.Thread(
            target=manejar_cliente,
            args=(cliente_socket, cliente_direccion, conn_db, lock)
        )
        hilo.start()


if __name__ == "__main__":
    main()
