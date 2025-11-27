-- ===========================================
-- BASE DE DATOS DEL SISTEMA HOTELERO
-- ===========================================

-- Crear la base de datos
CREATE DATABASE hotel_db;
USE hotel_db;

-- ===========================================
-- TABLA: huespedes
-- ===========================================
CREATE TABLE  huespedes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    dni VARCHAR(20) NOT NULL,
    nombre VARCHAR(100) NOT NULL,
    fecha_entrada DATETIME NOT NULL,
    fecha_salida DATETIME DEFAULT NULL,
    UNIQUE (dni)
);

-- Mostrar estructura
DESCRIBE huespedes;

-- ===========================================
-- Registro de prueba (opcional)
-- ===========================================
INSERT INTO huespedes (dni, nombre, fecha_entrada)
VALUES ('12345678', 'Ejemplo Usuario', NOW());
