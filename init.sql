CREATE TABLE IF NOT EXISTS juegos (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(255),
    genero VARCHAR(100),
    plataforma VARCHAR(100),
    fecha_lanzamiento DATE,
    precio FLOAT
);

INSERT INTO juegos (nombre, genero, plataforma, fecha_lanzamiento, precio) VALUES
('The Legend of Zelda: Breath of the Wild', 'Aventura', 'Nintendo Switch', '2017-03-03', 59.99),
('God of War', 'Acción', 'PlayStation 4', '2018-04-20', 39.99),
('Halo Infinite', 'Shooter', 'Xbox Series X', '2021-12-08', 59.99),
('Minecraft', 'Sandbox', 'PC', '2011-11-18', 26.95),
('Elden Ring', 'RPG', 'PC', '2022-02-25', 59.99);