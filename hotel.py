import sys
import mysql.connector
from datetime import datetime
from mysql.connector import Error
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QMessageBox, QFrame
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt

# ==============================
# CONFIGURACIÓN MYSQL
# ==============================
config = {
    'user': 'root',
    'password': '',  # Si tu root tiene contraseña, colócala aquí
    'host': '127.0.0.1',
    'port': '3306',
    'database': 'hotel_db'
}

def conectar_db():
    """
    Intenta conectar a MySQL. Maneja errores de usuario/contraseña.
    """
    try:
        conn = mysql.connector.connect(**config)
        return conn
    except Error as e:
        # Error 1045 = usuario o contraseña incorrectos
        if e.errno == 1045:
            QMessageBox.critical(None, "Error MySQL",
                                 "❌ Usuario o contraseña incorrectos.\n"
                                 "Verifica tu configuración en MySQL Workbench.")
        else:
            QMessageBox.critical(None, "Error MySQL",
                                 f"❌ Error al conectar:\n{e}")
        return None

# ==============================
# VENTANA PRINCIPAL
# ==============================
class VentanaHotel(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🏨 Sistema de Hotelería")
        self.setGeometry(400, 200, 400, 350)
        self.setStyleSheet("""
            QWidget {
                background-color: #f5f6fa;
                font-family: Arial;
            }
            QLineEdit {
                padding: 8px;
                border: 2px solid #ced6e0;
                border-radius: 10px;
                font-size: 14px;
            }
            QPushButton {
                background-color: #1e90ff;
                color: white;
                padding: 10px;
                border-radius: 10px;
                font-size: 15px;
            }
            QPushButton:hover {
                background-color: #3742fa;
            }
            QFrame {
                background: white;
                border-radius: 20px;
                padding: 20px;
                border: 1px solid #ced6e0;
            }
        """)
        self.crear_interfaz()

    def crear_interfaz(self):
        marco = QFrame()
        layout_marco = QVBoxLayout()
        layout_marco.setSpacing(15)

        titulo = QLabel("🏨 Sistema de Registro Hotelero")
        titulo.setFont(QFont("Arial", 18, QFont.Bold))
        titulo.setAlignment(Qt.AlignCenter)

        self.txt_dni = QLineEdit()
        self.txt_dni.setPlaceholderText("Ingrese DNI")

        self.txt_nombre = QLineEdit()
        self.txt_nombre.setPlaceholderText("Ingrese Nombre (solo para entrada)")

        btn_entrada = QPushButton("Registrar Entrada")
        btn_salida = QPushButton("Registrar Salida")
        btn_consultar = QPushButton("Consultar Huésped")

        btn_entrada.clicked.connect(self.registrar_entrada)
        btn_salida.clicked.connect(self.registrar_salida)
        btn_consultar.clicked.connect(self.consultar)

        layout_marco.addWidget(titulo)
        layout_marco.addWidget(self.txt_dni)
        layout_marco.addWidget(self.txt_nombre)
        layout_marco.addWidget(btn_entrada)
        layout_marco.addWidget(btn_salida)
        layout_marco.addWidget(btn_consultar)

        marco.setLayout(layout_marco)
        layout_final = QVBoxLayout()
        layout_final.addWidget(marco)
        self.setLayout(layout_final)

    # ==============================
    # FUNCIONES DE BASE DE DATOS
    # ==============================
    def registrar_entrada(self):
        dni = self.txt_dni.text().strip()
        nombre = self.txt_nombre.text().strip()

        if not dni.isdigit() or len(dni) != 8:
            return self.alerta("Error", "El DNI debe tener 8 números.")
        if not nombre:
            return self.alerta("Error", "Debe ingresar un Nombre.")

        conn = conectar_db()
        if not conn:
            return

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT fecha_salida FROM huespedes WHERE dni = %s", (dni,))
            resultado = cursor.fetchone()

            if resultado is not None and resultado[0] is None:
                return self.alerta("Advertencia", "Este huésped ya está alojado.")

            fecha_entrada = datetime.now()
            cursor.execute(
                "INSERT INTO huespedes (dni, nombre, fecha_entrada, fecha_salida) VALUES (%s, %s, %s, NULL)",
                (dni, nombre, fecha_entrada)
            )
            conn.commit()
            self.alerta("Éxito", f"Entrada registrada correctamente.\nHuésped: {nombre}")
            self.txt_dni.clear()
            self.txt_nombre.clear()
        except Error as e:
            self.alerta("Error", f"No se pudo registrar la entrada.\n{e}")
        finally:
            conn.close()

    def registrar_salida(self):
        dni = self.txt_dni.text().strip()

        if not dni.isdigit() or len(dni) != 8:
            return self.alerta("Error", "El DNI debe tener 8 números.")

        conn = conectar_db()
        if not conn:
            return

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT nombre, fecha_salida FROM huespedes WHERE dni = %s", (dni,))
            resultado = cursor.fetchone()

            if resultado is None:
                return self.alerta("Error", "DNI no encontrado.")

            nombre, fecha_salida = resultado
            if fecha_salida is not None:
                return self.alerta("Advertencia", "Este huésped ya registró salida.")

            fecha_salida = datetime.now()
            cursor.execute("UPDATE huespedes SET fecha_salida = %s WHERE dni = %s", (fecha_salida, dni))
            conn.commit()
            self.alerta("Salida Registrada", f"Salida registrada para {nombre}.")
            self.txt_dni.clear()
        except Error as e:
            self.alerta("Error", f"No se pudo registrar la salida.\n{e}")
        finally:
            conn.close()

    def consultar(self):
        dni = self.txt_dni.text().strip()

        if not dni.isdigit() or len(dni) != 8:
            return self.alerta("Error", "El DNI debe tener 8 números.")

        conn = conectar_db()
        if not conn:
            return

        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT nombre, fecha_entrada, fecha_salida FROM huespedes WHERE dni = %s",
                (dni,)
            )
            resultado = cursor.fetchone()

            if resultado is None:
                return self.alerta("Error", "Huésped no encontrado.")

            nombre, fecha_entrada, fecha_salida = resultado
            estado = "Alojado" if fecha_salida is None else "Finalizado"
            fecha_entrada_fmt = fecha_entrada.strftime("%d/%m/%Y %H:%M")
            fecha_salida_fmt = fecha_salida.strftime("%d/%m/%Y %H:%M") if fecha_salida else "Sin registrar"

            self.alerta(
                "Información del Huésped",
                f"Nombre: {nombre}\nDNI: {dni}\nEntrada: {fecha_entrada_fmt}\nSalida: {fecha_salida_fmt}\nEstado: {estado}"
            )
        except Error as e:
            self.alerta("Error", f"No se pudo consultar al huésped.\n{e}")
        finally:
            conn.close()

    # ==============================
    # ALERTAS
    # ==============================
    def alerta(self, titulo, mensaje):
        msg = QMessageBox()
        msg.setWindowTitle(titulo)
        msg.setText(mensaje)
        msg.exec_()

# ==============================
# EJECUCIÓN DEL PROGRAMA
# ==============================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    ventana = VentanaHotel()
    ventana.show()
    sys.exit(app.exec())
