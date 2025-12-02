-- Crear la base de datos (si no existe)
-- CREATE DATABASE enith_lemos_db;


-- Tabla usuarios
CREATE TABLE IF NOT EXISTS usuarios (
id SERIAL PRIMARY KEY,
username VARCHAR(100) UNIQUE NOT NULL,
password_hash TEXT NOT NULL,
nombre VARCHAR(200),
email VARCHAR(200) UNIQUE,
rol VARCHAR(50) DEFAULT 'cliente',
activo BOOLEAN DEFAULT TRUE,
created_at TIMESTAMP WITH TIME ZONE DEFAULT now()
);


-- Insertar un usuario admin (ejemplo):
-- INSERT INTO usuarios (username, password_hash, nombre, email, rol)
-- VALUES ('admin', 'hash_aqui', 'Administrador', 'admin@enithlemos.com', 'admin');