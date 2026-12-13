-- HOLOKAI demo-data import for MySQL Workbench.
-- TARGET IS FIXED: the script selects holokai_test and validates DATABASE() again.
-- It contains no production credentials and no plaintext passwords.
-- Source data: API/seed_demo_data.py at e1040ab. Dates stay relative to one seed timestamp.
-- Import in an otherwise idle Workbench connection. Do not run concurrently.
--
-- CUSTOMER PASSWORD SETUP (required before CALL, same Workbench connection):
-- 1) Choose one temporary strong password (12+ characters) for all 8 demo customers.
-- 2) From API, generate its pwdlib/Argon2id hash using the hidden prompt below.
--    The entered password is not echoed or saved; copy only the resulting hash.
-- 3) Run: SET @holokai_demo_password_hash = 'PASTE_ARGON2ID_HASH_HERE';
--    in this same Workbench query tab/connection, then execute this whole script.
--    Never save the hash or plaintext in the repository. The script clears the session variable.
--
-- PowerShell hash helper (run from API; requires the project's virtualenv):
-- .\.venv\Scripts\python.exe -c "import os; os.environ['SECRET_KEY']='local-hash-helper-only'; from getpass import getpass; from app.core.security import get_password_hash; print(get_password_hash(getpass('Shared demo customer password: ')))"
-- The dummy SECRET_KEY above is only to satisfy config import; password hashing does not use it.
--
-- Transaction data are inserted by a stored procedure with an EXIT HANDLER that ROLLBACKs
-- and RESIGNALs on any SQL error. The procedure is dropped after a successful CALL.
-- If an error happens before CALL, no business rows have been written. If CALL fails,
-- verify the transaction was rolled back before retrying; DROP PROCEDURE is safe to rerun.
-- Existing rows are preserved unless they are the reserved demo CUSTOMER accounts' password hashes.

USE holokai_test;

DROP PROCEDURE IF EXISTS holokai_test.import_demo_data;
DELIMITER $$
CREATE PROCEDURE holokai_test.import_demo_data()
BEGIN
    DECLARE v_admin_id BIGINT UNSIGNED DEFAULT NULL;
    DECLARE v_seed_now DATETIME;
    DECLARE v_conflict_count INT DEFAULT 0;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    IF DATABASE() IS NULL OR DATABASE() <> 'holokai_test' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Import blocked: select holokai_test only.';
    END IF;
    IF @holokai_demo_password_hash IS NULL
       OR CHAR_LENGTH(@holokai_demo_password_hash) > 255
       OR @holokai_demo_password_hash NOT LIKE '$argon2id$%' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Set a pwdlib Argon2id hash in @holokai_demo_password_hash first.';
    END IF;

    SELECT MIN(id) INTO v_admin_id
    FROM users WHERE role = 'ADMIN' AND status = 'ACTIVE';
    IF v_admin_id IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'An active ADMIN must exist in holokai_test first.';
    END IF;

    SET v_seed_now = NOW();
    START TRANSACTION;

    IF EXISTS (
        SELECT 1 FROM (
SELECT 'Pokémon TCG' AS `name`, 'Cartas, sobres y cajas selladas de Pokémon TCG.' AS `description`, 1 AS `is_active`
UNION ALL
SELECT 'Magic: The Gathering', 'Mazos y sobres para partidas de Magic: The Gathering.', 1
UNION ALL
SELECT 'Yu-Gi-Oh! TCG', 'Sobres, mazos y productos de Yu-Gi-Oh! TCG.', 1
UNION ALL
SELECT 'One Piece Card Game', 'Mazos y sobres coleccionables de One Piece Card Game.', 1
UNION ALL
SELECT 'Disney Lorcana', 'Productos de inicio y sobres coleccionables de Disney Lorcana.', 1
UNION ALL
SELECT 'Accesorios TCG', 'Fundas, carpetas, cajas y accesorios para proteger cartas.', 1
) AS src
        JOIN categories c ON c.name = src.name
        WHERE NOT (c.description <=> src.description) OR c.is_active <> src.is_active
    ) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'A demo category name exists with different data.';
    END IF;
    INSERT INTO categories (name, description, is_active)
    SELECT src.name, src.description, src.is_active FROM (
SELECT 'Pokémon TCG' AS `name`, 'Cartas, sobres y cajas selladas de Pokémon TCG.' AS `description`, 1 AS `is_active`
UNION ALL
SELECT 'Magic: The Gathering', 'Mazos y sobres para partidas de Magic: The Gathering.', 1
UNION ALL
SELECT 'Yu-Gi-Oh! TCG', 'Sobres, mazos y productos de Yu-Gi-Oh! TCG.', 1
UNION ALL
SELECT 'One Piece Card Game', 'Mazos y sobres coleccionables de One Piece Card Game.', 1
UNION ALL
SELECT 'Disney Lorcana', 'Productos de inicio y sobres coleccionables de Disney Lorcana.', 1
UNION ALL
SELECT 'Accesorios TCG', 'Fundas, carpetas, cajas y accesorios para proteger cartas.', 1
) AS src
    WHERE NOT EXISTS (SELECT 1 FROM categories c WHERE c.name = src.name);

    IF EXISTS (
        SELECT 1 FROM (
SELECT 'demo.customer01@example.test' AS `email`, 'Aina' AS `first_name`, 'Vega' AS `last_name`, '+34 600 000 101' AS `phone`, 'Calle de la Demo 1' AS `street`, 'Madrid' AS `city`, '28001' AS `postal_code`, 'Madrid' AS `province`, 'España' AS `country`
UNION ALL
SELECT 'demo.customer02@example.test', 'Leo', 'Soler', '+34 600 000 102', 'Calle del Pixel 2', 'Barcelona', '08001', 'Barcelona', 'España'
UNION ALL
SELECT 'demo.customer03@example.test', 'Mara', 'Costa', '+34 600 000 103', 'Avenida del Juego 3', 'Valencia', '46001', 'Valencia', 'España'
UNION ALL
SELECT 'demo.customer04@example.test', 'Nico', 'Ríos', '+34 600 000 104', 'Plaza de Pruebas 4', 'Sevilla', '41001', 'Sevilla', 'España'
UNION ALL
SELECT 'demo.customer05@example.test', 'Iria', 'Lago', '+34 600 000 105', 'Calle del Dado 5', 'Bilbao', '48001', 'Bilbao', 'España'
UNION ALL
SELECT 'demo.customer06@example.test', 'Gael', 'Mar', '+34 600 000 106', 'Paseo de Cartas 6', 'Zaragoza', '50001', 'Zaragoza', 'España'
UNION ALL
SELECT 'demo.customer07@example.test', 'Noa', 'Cruz', '+34 600 000 107', 'Calle de la Tienda 7', 'Málaga', '29001', 'Málaga', 'España'
UNION ALL
SELECT 'demo.customer08@example.test', 'Eric', 'Sol', '+34 600 000 108', 'Rúa de la Baraja 8', 'A Coruña', '15001', 'A Coruña', 'España'
) AS src
        JOIN users u ON u.email = src.email
        WHERE u.role <> 'CUSTOMER' OR u.status <> 'ACTIVE'
    ) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'A reserved demo email belongs to a non-active CUSTOMER.';
    END IF;
    INSERT INTO users (first_name, last_name, email, password_hash, phone, role, status)
    SELECT src.first_name, src.last_name, src.email, @holokai_demo_password_hash,
           src.phone, 'CUSTOMER', 'ACTIVE'
    FROM (
SELECT 'demo.customer01@example.test' AS `email`, 'Aina' AS `first_name`, 'Vega' AS `last_name`, '+34 600 000 101' AS `phone`, 'Calle de la Demo 1' AS `street`, 'Madrid' AS `city`, '28001' AS `postal_code`, 'Madrid' AS `province`, 'España' AS `country`
UNION ALL
SELECT 'demo.customer02@example.test', 'Leo', 'Soler', '+34 600 000 102', 'Calle del Pixel 2', 'Barcelona', '08001', 'Barcelona', 'España'
UNION ALL
SELECT 'demo.customer03@example.test', 'Mara', 'Costa', '+34 600 000 103', 'Avenida del Juego 3', 'Valencia', '46001', 'Valencia', 'España'
UNION ALL
SELECT 'demo.customer04@example.test', 'Nico', 'Ríos', '+34 600 000 104', 'Plaza de Pruebas 4', 'Sevilla', '41001', 'Sevilla', 'España'
UNION ALL
SELECT 'demo.customer05@example.test', 'Iria', 'Lago', '+34 600 000 105', 'Calle del Dado 5', 'Bilbao', '48001', 'Bilbao', 'España'
UNION ALL
SELECT 'demo.customer06@example.test', 'Gael', 'Mar', '+34 600 000 106', 'Paseo de Cartas 6', 'Zaragoza', '50001', 'Zaragoza', 'España'
UNION ALL
SELECT 'demo.customer07@example.test', 'Noa', 'Cruz', '+34 600 000 107', 'Calle de la Tienda 7', 'Málaga', '29001', 'Málaga', 'España'
UNION ALL
SELECT 'demo.customer08@example.test', 'Eric', 'Sol', '+34 600 000 108', 'Rúa de la Baraja 8', 'A Coruña', '15001', 'A Coruña', 'España'
) AS src
    WHERE NOT EXISTS (SELECT 1 FROM users u WHERE u.email = src.email);
    UPDATE users u
    JOIN (
SELECT 'demo.customer01@example.test' AS `email`, 'Aina' AS `first_name`, 'Vega' AS `last_name`, '+34 600 000 101' AS `phone`, 'Calle de la Demo 1' AS `street`, 'Madrid' AS `city`, '28001' AS `postal_code`, 'Madrid' AS `province`, 'España' AS `country`
UNION ALL
SELECT 'demo.customer02@example.test', 'Leo', 'Soler', '+34 600 000 102', 'Calle del Pixel 2', 'Barcelona', '08001', 'Barcelona', 'España'
UNION ALL
SELECT 'demo.customer03@example.test', 'Mara', 'Costa', '+34 600 000 103', 'Avenida del Juego 3', 'Valencia', '46001', 'Valencia', 'España'
UNION ALL
SELECT 'demo.customer04@example.test', 'Nico', 'Ríos', '+34 600 000 104', 'Plaza de Pruebas 4', 'Sevilla', '41001', 'Sevilla', 'España'
UNION ALL
SELECT 'demo.customer05@example.test', 'Iria', 'Lago', '+34 600 000 105', 'Calle del Dado 5', 'Bilbao', '48001', 'Bilbao', 'España'
UNION ALL
SELECT 'demo.customer06@example.test', 'Gael', 'Mar', '+34 600 000 106', 'Paseo de Cartas 6', 'Zaragoza', '50001', 'Zaragoza', 'España'
UNION ALL
SELECT 'demo.customer07@example.test', 'Noa', 'Cruz', '+34 600 000 107', 'Calle de la Tienda 7', 'Málaga', '29001', 'Málaga', 'España'
UNION ALL
SELECT 'demo.customer08@example.test', 'Eric', 'Sol', '+34 600 000 108', 'Rúa de la Baraja 8', 'A Coruña', '15001', 'A Coruña', 'España'
) AS src ON src.email = u.email
    SET u.password_hash = @holokai_demo_password_hash
    WHERE u.role = 'CUSTOMER' AND u.status = 'ACTIVE';

    IF EXISTS (
        SELECT 1 FROM (
SELECT 'HK-DEMO-PKM-001' AS `sku`, 'Pikachu · Base Set 58' AS `name`, 'Pokémon TCG' AS `category_name`, 'Carta individual de demostración; referencia Base Set 58.' AS `description`, 1.50 AS `price`, 20 AS `stock`, 'ACTIVE' AS `status`, 1 AS `is_featured`, 0 AS `is_new`
UNION ALL
SELECT 'HK-DEMO-PKM-002', 'Charizard · Base Set 4', 'Pokémon TCG', 'Carta individual de demostración; referencia Base Set 4.', 95.00, 1, 'ACTIVE', 1, 0
UNION ALL
SELECT 'HK-DEMO-PKM-003', 'Mewtwo · Base Set 10', 'Pokémon TCG', 'Carta individual de demostración; referencia Base Set 10.', 8.00, 7, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-PKM-004', 'Sobre Pokémon TCG · unidad demo', 'Pokémon TCG', 'Sobre sellado de demostración; edición no especificada.', 5.00, 24, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-MTG-005', 'Caja de sobres Magic · demo', 'Magic: The Gathering', 'Caja de sobres de demostración; edición no especificada.', 119.99, 4, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-YGO-006', 'Sobre Yu-Gi-Oh! TCG · unidad demo', 'Yu-Gi-Oh! TCG', 'Sobre sellado de demostración; edición no especificada.', 4.50, 18, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-OP-007', 'Sobre One Piece Card Game · unidad demo', 'One Piece Card Game', 'Sobre sellado de demostración; edición no especificada.', 5.00, 16, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-ACC-008', 'Fundas estándar · 100 unidades', 'Accesorios TCG', 'Fundas genéricas de tamaño estándar para cartas TCG.', 8.50, 29, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-ACC-009', 'Deck box estándar', 'Accesorios TCG', 'Caja rígida genérica para guardar una baraja estándar.', 6.00, 14, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-ACC-010', 'Set de dados contadores · 6 unidades', 'Accesorios TCG', 'Seis dados para contadores durante partidas y torneos.', 4.00, 20, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-PKM-011', 'Booster Box Escarlata y Púrpura', 'Pokémon TCG', 'Caja de sobres para ampliar una colección de Pokémon TCG.', 139.90, 7, 'ACTIVE', 1, 0
UNION ALL
SELECT 'HK-DEMO-PKM-012', 'ETB Pokémon 151', 'Pokémon TCG', 'Caja de entrenador con accesorios y sobres de colección.', 54.90, 6, 'ACTIVE', 1, 0
UNION ALL
SELECT 'HK-DEMO-PKM-013', 'Colección especial Mew VMAX', 'Pokémon TCG', 'Colección de exhibición con carta promocional y sobres.', 39.90, 5, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-PKM-014', 'Carpeta Pokémon · 9 bolsillos', 'Accesorios TCG', 'Carpeta de sobremesa para organizar cartas de una colección.', 19.90, 11, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-MTG-015', 'Mazo Commander · Valle de Bloomburrow', 'Magic: The Gathering', 'Mazo de Commander listo para jugar con temática de Bloomburrow.', 44.90, 5, 'ACTIVE', 1, 0
UNION ALL
SELECT 'HK-DEMO-MTG-016', 'Sobre Draft · Innistrad Remastered', 'Magic: The Gathering', 'Sobre de draft para partidas limitadas y colección.', 6.90, 18, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-MTG-017', 'Bundle Magic Foundations', 'Magic: The Gathering', 'Bundle de iniciación con sobres y accesorios de juego.', 49.90, 5, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-YGO-018', 'Structure Deck · Crimson King', 'Yu-Gi-Oh! TCG', 'Mazo estructurado para empezar a jugar o ampliar una estrategia.', 12.90, 9, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-YGO-019', 'Sobre · Phantom Nightmare', 'Yu-Gi-Oh! TCG', 'Sobre de expansión para colección y construcción de mazos.', 4.50, 21, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-YGO-020', 'Caja de sobres · Duelist Nexus', 'Yu-Gi-Oh! TCG', 'Caja de expansión en formato de sobres individuales.', 79.90, 4, 'ACTIVE', 1, 0
UNION ALL
SELECT 'HK-DEMO-OP-021', 'Starter Deck · Uta', 'One Piece Card Game', 'Mazo inicial temático preparado para jugar.', 14.90, 9, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-OP-022', 'Sobre OP-07 · 500 Years in the Future', 'One Piece Card Game', 'Sobre de expansión para ampliar mazos y colección.', 5.50, 24, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-OP-023', 'Starter Deck · Whitebeard Pirates', 'One Piece Card Game', 'Mazo de inicio con estrategia centrada en los Piratas de Barbablanca.', 14.90, 8, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-LOR-024', 'Starter Deck · Into the Inklands', 'Disney Lorcana', 'Mazo de inicio para aprender las reglas y jugar partidas casuales.', 17.90, 7, 'ACTIVE', 1, 0
UNION ALL
SELECT 'HK-DEMO-LOR-025', 'Sobre · Ursula''s Return', 'Disney Lorcana', 'Sobre de expansión para colección y construcción de mazos.', 5.90, 22, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-LOR-026', 'Gift Set · The First Chapter', 'Disney Lorcana', 'Set de colección con sobres y contenido de inicio.', 34.90, 3, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-ACC-027', 'Carpeta TCG · 12 bolsillos', 'Accesorios TCG', 'Carpeta de gran capacidad con bolsillos para cartas estándar.', 24.90, 8, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-ACC-028', 'Deck box premium · cierre magnético', 'Accesorios TCG', 'Caja acolchada con cierre magnético para proteger una baraja.', 16.90, 10, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-ACC-029', 'Fundas mate · 100 unidades', 'Accesorios TCG', 'Fundas mate tamaño estándar para barajas de juego frecuente.', 10.90, 17, 'ACTIVE', 0, 0
) AS src
        JOIN categories c ON c.name = src.category_name
        JOIN products p ON p.sku = src.sku
        WHERE NOT (p.category_id <=> c.id)
           OR NOT (p.name <=> src.name)
           OR NOT (p.description <=> src.description)
           OR NOT (p.price <=> src.price)
           OR NOT (p.stock <=> src.stock)
           OR NOT (p.status <=> src.status)
           OR NOT (p.is_featured <=> src.is_featured)
           OR NOT (p.is_new <=> src.is_new)
    ) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'A demo SKU exists with data different from this import.';
    END IF;
    INSERT INTO products (category_id, name, sku, description, price, stock, status, is_featured, is_new)
    SELECT c.id, src.name, src.sku, src.description, src.price, src.stock, src.status, src.is_featured, src.is_new
    FROM (
SELECT 'HK-DEMO-PKM-001' AS `sku`, 'Pikachu · Base Set 58' AS `name`, 'Pokémon TCG' AS `category_name`, 'Carta individual de demostración; referencia Base Set 58.' AS `description`, 1.50 AS `price`, 20 AS `stock`, 'ACTIVE' AS `status`, 1 AS `is_featured`, 0 AS `is_new`
UNION ALL
SELECT 'HK-DEMO-PKM-002', 'Charizard · Base Set 4', 'Pokémon TCG', 'Carta individual de demostración; referencia Base Set 4.', 95.00, 1, 'ACTIVE', 1, 0
UNION ALL
SELECT 'HK-DEMO-PKM-003', 'Mewtwo · Base Set 10', 'Pokémon TCG', 'Carta individual de demostración; referencia Base Set 10.', 8.00, 7, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-PKM-004', 'Sobre Pokémon TCG · unidad demo', 'Pokémon TCG', 'Sobre sellado de demostración; edición no especificada.', 5.00, 24, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-MTG-005', 'Caja de sobres Magic · demo', 'Magic: The Gathering', 'Caja de sobres de demostración; edición no especificada.', 119.99, 4, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-YGO-006', 'Sobre Yu-Gi-Oh! TCG · unidad demo', 'Yu-Gi-Oh! TCG', 'Sobre sellado de demostración; edición no especificada.', 4.50, 18, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-OP-007', 'Sobre One Piece Card Game · unidad demo', 'One Piece Card Game', 'Sobre sellado de demostración; edición no especificada.', 5.00, 16, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-ACC-008', 'Fundas estándar · 100 unidades', 'Accesorios TCG', 'Fundas genéricas de tamaño estándar para cartas TCG.', 8.50, 29, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-ACC-009', 'Deck box estándar', 'Accesorios TCG', 'Caja rígida genérica para guardar una baraja estándar.', 6.00, 14, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-ACC-010', 'Set de dados contadores · 6 unidades', 'Accesorios TCG', 'Seis dados para contadores durante partidas y torneos.', 4.00, 20, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-PKM-011', 'Booster Box Escarlata y Púrpura', 'Pokémon TCG', 'Caja de sobres para ampliar una colección de Pokémon TCG.', 139.90, 7, 'ACTIVE', 1, 0
UNION ALL
SELECT 'HK-DEMO-PKM-012', 'ETB Pokémon 151', 'Pokémon TCG', 'Caja de entrenador con accesorios y sobres de colección.', 54.90, 6, 'ACTIVE', 1, 0
UNION ALL
SELECT 'HK-DEMO-PKM-013', 'Colección especial Mew VMAX', 'Pokémon TCG', 'Colección de exhibición con carta promocional y sobres.', 39.90, 5, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-PKM-014', 'Carpeta Pokémon · 9 bolsillos', 'Accesorios TCG', 'Carpeta de sobremesa para organizar cartas de una colección.', 19.90, 11, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-MTG-015', 'Mazo Commander · Valle de Bloomburrow', 'Magic: The Gathering', 'Mazo de Commander listo para jugar con temática de Bloomburrow.', 44.90, 5, 'ACTIVE', 1, 0
UNION ALL
SELECT 'HK-DEMO-MTG-016', 'Sobre Draft · Innistrad Remastered', 'Magic: The Gathering', 'Sobre de draft para partidas limitadas y colección.', 6.90, 18, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-MTG-017', 'Bundle Magic Foundations', 'Magic: The Gathering', 'Bundle de iniciación con sobres y accesorios de juego.', 49.90, 5, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-YGO-018', 'Structure Deck · Crimson King', 'Yu-Gi-Oh! TCG', 'Mazo estructurado para empezar a jugar o ampliar una estrategia.', 12.90, 9, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-YGO-019', 'Sobre · Phantom Nightmare', 'Yu-Gi-Oh! TCG', 'Sobre de expansión para colección y construcción de mazos.', 4.50, 21, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-YGO-020', 'Caja de sobres · Duelist Nexus', 'Yu-Gi-Oh! TCG', 'Caja de expansión en formato de sobres individuales.', 79.90, 4, 'ACTIVE', 1, 0
UNION ALL
SELECT 'HK-DEMO-OP-021', 'Starter Deck · Uta', 'One Piece Card Game', 'Mazo inicial temático preparado para jugar.', 14.90, 9, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-OP-022', 'Sobre OP-07 · 500 Years in the Future', 'One Piece Card Game', 'Sobre de expansión para ampliar mazos y colección.', 5.50, 24, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-OP-023', 'Starter Deck · Whitebeard Pirates', 'One Piece Card Game', 'Mazo de inicio con estrategia centrada en los Piratas de Barbablanca.', 14.90, 8, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-LOR-024', 'Starter Deck · Into the Inklands', 'Disney Lorcana', 'Mazo de inicio para aprender las reglas y jugar partidas casuales.', 17.90, 7, 'ACTIVE', 1, 0
UNION ALL
SELECT 'HK-DEMO-LOR-025', 'Sobre · Ursula''s Return', 'Disney Lorcana', 'Sobre de expansión para colección y construcción de mazos.', 5.90, 22, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-LOR-026', 'Gift Set · The First Chapter', 'Disney Lorcana', 'Set de colección con sobres y contenido de inicio.', 34.90, 3, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-ACC-027', 'Carpeta TCG · 12 bolsillos', 'Accesorios TCG', 'Carpeta de gran capacidad con bolsillos para cartas estándar.', 24.90, 8, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-ACC-028', 'Deck box premium · cierre magnético', 'Accesorios TCG', 'Caja acolchada con cierre magnético para proteger una baraja.', 16.90, 10, 'ACTIVE', 0, 0
UNION ALL
SELECT 'HK-DEMO-ACC-029', 'Fundas mate · 100 unidades', 'Accesorios TCG', 'Fundas mate tamaño estándar para barajas de juego frecuente.', 10.90, 17, 'ACTIVE', 0, 0
) AS src
    JOIN categories c ON c.name = src.category_name
    WHERE NOT EXISTS (SELECT 1 FROM products p WHERE p.sku = src.sku);

    IF EXISTS (
        SELECT 1 FROM (
SELECT 'HK-DEMO-PKM-001' AS `sku`, 'https://assets.tcgdex.net/en/base/base1/58/high.webp' AS `image_url`, 1 AS `is_main`, 0 AS `position`
UNION ALL
SELECT 'HK-DEMO-PKM-002', 'https://assets.tcgdex.net/en/base/base1/4/high.webp', 1, 0
) AS src
        JOIN products p ON p.sku = src.sku
        JOIN product_images i ON i.product_id = p.id AND i.is_main = 1
        WHERE NOT (i.image_url <=> src.image_url)
    ) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'A demo product already has a different main image.';
    END IF;
    UPDATE product_images i
    JOIN products p ON p.id = i.product_id
    JOIN (
SELECT 'HK-DEMO-PKM-001' AS `sku`, 'https://assets.tcgdex.net/en/base/base1/58/high.webp' AS `image_url`, 1 AS `is_main`, 0 AS `position`
UNION ALL
SELECT 'HK-DEMO-PKM-002', 'https://assets.tcgdex.net/en/base/base1/4/high.webp', 1, 0
) AS src ON src.sku = p.sku AND src.image_url = i.image_url
    SET i.is_main = 1, i.position = 0;
    INSERT INTO product_images (product_id, image_url, is_main, position)
    SELECT p.id, src.image_url, src.is_main, src.position
    FROM (
SELECT 'HK-DEMO-PKM-001' AS `sku`, 'https://assets.tcgdex.net/en/base/base1/58/high.webp' AS `image_url`, 1 AS `is_main`, 0 AS `position`
UNION ALL
SELECT 'HK-DEMO-PKM-002', 'https://assets.tcgdex.net/en/base/base1/4/high.webp', 1, 0
) AS src
    JOIN products p ON p.sku = src.sku
    WHERE NOT EXISTS (
        SELECT 1 FROM product_images i
        WHERE i.product_id = p.id AND i.image_url = src.image_url
    );

    IF EXISTS (
        SELECT 1 FROM (
SELECT 'demo.customer01@example.test' AS `email`, 'Aina' AS `first_name`, 'Vega' AS `last_name`, '+34 600 000 101' AS `phone`, 'Calle de la Demo 1' AS `street`, 'Madrid' AS `city`, '28001' AS `postal_code`, 'Madrid' AS `province`, 'España' AS `country`
UNION ALL
SELECT 'demo.customer02@example.test', 'Leo', 'Soler', '+34 600 000 102', 'Calle del Pixel 2', 'Barcelona', '08001', 'Barcelona', 'España'
UNION ALL
SELECT 'demo.customer03@example.test', 'Mara', 'Costa', '+34 600 000 103', 'Avenida del Juego 3', 'Valencia', '46001', 'Valencia', 'España'
UNION ALL
SELECT 'demo.customer04@example.test', 'Nico', 'Ríos', '+34 600 000 104', 'Plaza de Pruebas 4', 'Sevilla', '41001', 'Sevilla', 'España'
UNION ALL
SELECT 'demo.customer05@example.test', 'Iria', 'Lago', '+34 600 000 105', 'Calle del Dado 5', 'Bilbao', '48001', 'Bilbao', 'España'
UNION ALL
SELECT 'demo.customer06@example.test', 'Gael', 'Mar', '+34 600 000 106', 'Paseo de Cartas 6', 'Zaragoza', '50001', 'Zaragoza', 'España'
UNION ALL
SELECT 'demo.customer07@example.test', 'Noa', 'Cruz', '+34 600 000 107', 'Calle de la Tienda 7', 'Málaga', '29001', 'Málaga', 'España'
UNION ALL
SELECT 'demo.customer08@example.test', 'Eric', 'Sol', '+34 600 000 108', 'Rúa de la Baraja 8', 'A Coruña', '15001', 'A Coruña', 'España'
) AS src
        JOIN users u ON u.email = src.email
        JOIN addresses a ON a.user_id = u.id AND a.is_default = 1
        WHERE NOT (a.street <=> src.street) OR NOT (a.city <=> src.city)
    ) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'A demo customer has a different default address; import stopped safely.';
    END IF;
    UPDATE addresses a
    JOIN users u ON u.id = a.user_id
    JOIN (
SELECT 'demo.customer01@example.test' AS `email`, 'Aina' AS `first_name`, 'Vega' AS `last_name`, '+34 600 000 101' AS `phone`, 'Calle de la Demo 1' AS `street`, 'Madrid' AS `city`, '28001' AS `postal_code`, 'Madrid' AS `province`, 'España' AS `country`
UNION ALL
SELECT 'demo.customer02@example.test', 'Leo', 'Soler', '+34 600 000 102', 'Calle del Pixel 2', 'Barcelona', '08001', 'Barcelona', 'España'
UNION ALL
SELECT 'demo.customer03@example.test', 'Mara', 'Costa', '+34 600 000 103', 'Avenida del Juego 3', 'Valencia', '46001', 'Valencia', 'España'
UNION ALL
SELECT 'demo.customer04@example.test', 'Nico', 'Ríos', '+34 600 000 104', 'Plaza de Pruebas 4', 'Sevilla', '41001', 'Sevilla', 'España'
UNION ALL
SELECT 'demo.customer05@example.test', 'Iria', 'Lago', '+34 600 000 105', 'Calle del Dado 5', 'Bilbao', '48001', 'Bilbao', 'España'
UNION ALL
SELECT 'demo.customer06@example.test', 'Gael', 'Mar', '+34 600 000 106', 'Paseo de Cartas 6', 'Zaragoza', '50001', 'Zaragoza', 'España'
UNION ALL
SELECT 'demo.customer07@example.test', 'Noa', 'Cruz', '+34 600 000 107', 'Calle de la Tienda 7', 'Málaga', '29001', 'Málaga', 'España'
UNION ALL
SELECT 'demo.customer08@example.test', 'Eric', 'Sol', '+34 600 000 108', 'Rúa de la Baraja 8', 'A Coruña', '15001', 'A Coruña', 'España'
) AS src ON src.email = u.email AND src.street = a.street AND src.city = a.city
    SET a.is_default = 1
    WHERE a.is_default IS NULL OR a.is_default <> 1;
    INSERT INTO addresses (user_id, recipient_name, phone, street, city, postal_code, province, country, is_default)
    SELECT u.id, CONCAT(src.first_name, ' ', src.last_name), src.phone,
           src.street, src.city, src.postal_code, src.province, src.country, 1
    FROM (
SELECT 'demo.customer01@example.test' AS `email`, 'Aina' AS `first_name`, 'Vega' AS `last_name`, '+34 600 000 101' AS `phone`, 'Calle de la Demo 1' AS `street`, 'Madrid' AS `city`, '28001' AS `postal_code`, 'Madrid' AS `province`, 'España' AS `country`
UNION ALL
SELECT 'demo.customer02@example.test', 'Leo', 'Soler', '+34 600 000 102', 'Calle del Pixel 2', 'Barcelona', '08001', 'Barcelona', 'España'
UNION ALL
SELECT 'demo.customer03@example.test', 'Mara', 'Costa', '+34 600 000 103', 'Avenida del Juego 3', 'Valencia', '46001', 'Valencia', 'España'
UNION ALL
SELECT 'demo.customer04@example.test', 'Nico', 'Ríos', '+34 600 000 104', 'Plaza de Pruebas 4', 'Sevilla', '41001', 'Sevilla', 'España'
UNION ALL
SELECT 'demo.customer05@example.test', 'Iria', 'Lago', '+34 600 000 105', 'Calle del Dado 5', 'Bilbao', '48001', 'Bilbao', 'España'
UNION ALL
SELECT 'demo.customer06@example.test', 'Gael', 'Mar', '+34 600 000 106', 'Paseo de Cartas 6', 'Zaragoza', '50001', 'Zaragoza', 'España'
UNION ALL
SELECT 'demo.customer07@example.test', 'Noa', 'Cruz', '+34 600 000 107', 'Calle de la Tienda 7', 'Málaga', '29001', 'Málaga', 'España'
UNION ALL
SELECT 'demo.customer08@example.test', 'Eric', 'Sol', '+34 600 000 108', 'Rúa de la Baraja 8', 'A Coruña', '15001', 'A Coruña', 'España'
) AS src
    JOIN users u ON u.email = src.email
    WHERE NOT EXISTS (
        SELECT 1 FROM addresses a
        WHERE a.user_id = u.id AND a.street = src.street AND a.city = src.city
    );

    IF EXISTS (
        SELECT 1 FROM coupons c
        WHERE c.code = 'HOLOKAI-TEST-10'
          AND (c.discount_type <> 'PERCENTAGE' OR c.discount_value <> 10.00 OR c.min_purchase <> 0.00 OR c.max_uses <> 100)
    ) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'HOLOKAI-TEST-10 exists with different coupon rules.';
    END IF;
    INSERT INTO coupons (code, description, discount_type, discount_value, min_purchase, max_uses, used_count, start_date, end_date, is_active)
    SELECT 'HOLOKAI-TEST-10', 'Descuento de demostración para holokai_test.', 'PERCENTAGE', 10.00, 0.00, 100, 0,
           TIMESTAMPADD(DAY, -60, v_seed_now), TIMESTAMPADD(DAY, 365, v_seed_now), 1
    WHERE NOT EXISTS (SELECT 1 FROM coupons WHERE code = 'HOLOKAI-TEST-10');

    IF EXISTS (
        SELECT 1 FROM (
SELECT 'HOLOKAI Demo · Torneo Pokémon TCG' AS `title`, 'Rondas suizas y final al mejor de tres para jugadores de Pokémon TCG.' AS `description`, 'TOURNAMENT' AS `event_type`, 'Pokémon TCG' AS `game_name`, NULL AS `image_url`, 'HOLOKAI · evento de demostración' AS `location`, 7 AS `day_offset`, 3 AS `duration_hours`, 16 AS `max_participants`, 0.00 AS `entry_fee`, 'Vales de tienda para los tres primeros puestos.' AS `prize_description`, 'PUBLISHED' AS `status`
UNION ALL
SELECT 'HOLOKAI Demo · Torneo Magic: The Gathering', 'Torneo Commander casual con inscripción gratuita y rondas abiertas.', 'TOURNAMENT', 'Magic: The Gathering', NULL, 'HOLOKAI · evento de demostración', 14, 3, 12, 0.00, 'Accesorios TCG para la clasificación final.', 'PUBLISHED'
UNION ALL
SELECT 'HOLOKAI Demo · Torneo multijuego TCG', 'Encuentro de tienda con mesas para varios juegos de cartas.', 'TOURNAMENT', 'Varios juegos TCG', NULL, 'HOLOKAI · evento de demostración', 21, 3, 24, 0.00, 'Lote de sobres para el podio.', 'PUBLISHED'
UNION ALL
SELECT 'HOLOKAI Demo · Lorcana en Inklands', 'Jornada de Disney Lorcana con rondas suizas y premios de participación.', 'TOURNAMENT', 'Disney Lorcana', NULL, 'HOLOKAI · evento de demostración', -24, 3, 16, 0.00, 'Mazos de inicio y sobres para el podio.', 'COMPLETED'
UNION ALL
SELECT 'HOLOKAI Demo · One Piece Card Game OP-06', 'Torneo de tienda de One Piece Card Game con clasificación final.', 'TOURNAMENT', 'One Piece Card Game', NULL, 'HOLOKAI · evento de demostración', -45, 3, 16, 0.00, 'Accesorios y sobres para los primeros puestos.', 'COMPLETED'
) AS src
        JOIN events e ON e.title = src.title
        WHERE NOT (e.description <=> src.description)
           OR NOT (e.event_type <=> src.event_type)
           OR NOT (e.game_name <=> src.game_name)
           OR NOT (e.location <=> src.location)
           OR NOT (e.max_participants <=> src.max_participants)
           OR NOT (e.entry_fee <=> src.entry_fee)
           OR NOT (e.prize_description <=> src.prize_description)
           OR NOT (e.status <=> src.status)
    ) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'A demo event title exists with incompatible event data.';
    END IF;
    INSERT INTO events (title, description, event_type, game_name, image_url, location, event_date, end_date,
                        max_participants, entry_fee, prize_description, status, created_by)
    SELECT src.title, src.description, src.event_type, src.game_name, src.image_url, src.location,
           TIMESTAMPADD(DAY, src.day_offset, v_seed_now),
           TIMESTAMPADD(HOUR, src.duration_hours, TIMESTAMPADD(DAY, src.day_offset, v_seed_now)),
           src.max_participants, src.entry_fee, src.prize_description, src.status, v_admin_id
    FROM (
SELECT 'HOLOKAI Demo · Torneo Pokémon TCG' AS `title`, 'Rondas suizas y final al mejor de tres para jugadores de Pokémon TCG.' AS `description`, 'TOURNAMENT' AS `event_type`, 'Pokémon TCG' AS `game_name`, NULL AS `image_url`, 'HOLOKAI · evento de demostración' AS `location`, 7 AS `day_offset`, 3 AS `duration_hours`, 16 AS `max_participants`, 0.00 AS `entry_fee`, 'Vales de tienda para los tres primeros puestos.' AS `prize_description`, 'PUBLISHED' AS `status`
UNION ALL
SELECT 'HOLOKAI Demo · Torneo Magic: The Gathering', 'Torneo Commander casual con inscripción gratuita y rondas abiertas.', 'TOURNAMENT', 'Magic: The Gathering', NULL, 'HOLOKAI · evento de demostración', 14, 3, 12, 0.00, 'Accesorios TCG para la clasificación final.', 'PUBLISHED'
UNION ALL
SELECT 'HOLOKAI Demo · Torneo multijuego TCG', 'Encuentro de tienda con mesas para varios juegos de cartas.', 'TOURNAMENT', 'Varios juegos TCG', NULL, 'HOLOKAI · evento de demostración', 21, 3, 24, 0.00, 'Lote de sobres para el podio.', 'PUBLISHED'
UNION ALL
SELECT 'HOLOKAI Demo · Lorcana en Inklands', 'Jornada de Disney Lorcana con rondas suizas y premios de participación.', 'TOURNAMENT', 'Disney Lorcana', NULL, 'HOLOKAI · evento de demostración', -24, 3, 16, 0.00, 'Mazos de inicio y sobres para el podio.', 'COMPLETED'
UNION ALL
SELECT 'HOLOKAI Demo · One Piece Card Game OP-06', 'Torneo de tienda de One Piece Card Game con clasificación final.', 'TOURNAMENT', 'One Piece Card Game', NULL, 'HOLOKAI · evento de demostración', -45, 3, 16, 0.00, 'Accesorios y sobres para los primeros puestos.', 'COMPLETED'
) AS src
    WHERE NOT EXISTS (SELECT 1 FROM events e WHERE e.title = src.title);

    INSERT INTO event_registrations (event_id, user_id, status, payment_status)
    SELECT e.id, u.id, src.status, src.payment_status
    FROM (
SELECT 'HOLOKAI Demo · Lorcana en Inklands' AS `event_title`, 'demo.customer01@example.test' AS `email`, 'ATTENDED' AS `status`, 'NOT_REQUIRED' AS `payment_status`
UNION ALL
SELECT 'HOLOKAI Demo · Lorcana en Inklands', 'demo.customer02@example.test', 'ATTENDED', 'NOT_REQUIRED'
UNION ALL
SELECT 'HOLOKAI Demo · Lorcana en Inklands', 'demo.customer03@example.test', 'ATTENDED', 'NOT_REQUIRED'
UNION ALL
SELECT 'HOLOKAI Demo · One Piece Card Game OP-06', 'demo.customer04@example.test', 'ATTENDED', 'NOT_REQUIRED'
UNION ALL
SELECT 'HOLOKAI Demo · One Piece Card Game OP-06', 'demo.customer05@example.test', 'ATTENDED', 'NOT_REQUIRED'
UNION ALL
SELECT 'HOLOKAI Demo · One Piece Card Game OP-06', 'demo.customer06@example.test', 'ATTENDED', 'NOT_REQUIRED'
) AS src
    JOIN events e ON e.title = src.event_title
    JOIN users u ON u.email = src.email
    WHERE NOT EXISTS (
        SELECT 1 FROM event_registrations r WHERE r.event_id = e.id AND r.user_id = u.id
    );

    INSERT INTO event_results (event_id, user_id, position, points, prize, notes)
    SELECT e.id, u.id, src.position, src.points, src.prize, src.notes
    FROM (
SELECT 'HOLOKAI Demo · Lorcana en Inklands' AS `event_title`, 'demo.customer01@example.test' AS `email`, 1 AS `position`, 30.00 AS `points`, 'Vale de tienda de demostración' AS `prize`, 'Clasificación de demostración · puesto 1.' AS `notes`
UNION ALL
SELECT 'HOLOKAI Demo · Lorcana en Inklands', 'demo.customer02@example.test', 2, 24.00, 'Lote de sobres de demostración', 'Clasificación de demostración · puesto 2.'
UNION ALL
SELECT 'HOLOKAI Demo · Lorcana en Inklands', 'demo.customer03@example.test', 3, 18.00, 'Accesorio TCG de demostración', 'Clasificación de demostración · puesto 3.'
UNION ALL
SELECT 'HOLOKAI Demo · One Piece Card Game OP-06', 'demo.customer04@example.test', 1, 30.00, 'Vale de tienda de demostración', 'Clasificación de demostración · puesto 1.'
UNION ALL
SELECT 'HOLOKAI Demo · One Piece Card Game OP-06', 'demo.customer05@example.test', 2, 24.00, 'Lote de sobres de demostración', 'Clasificación de demostración · puesto 2.'
UNION ALL
SELECT 'HOLOKAI Demo · One Piece Card Game OP-06', 'demo.customer06@example.test', 3, 18.00, 'Accesorio TCG de demostración', 'Clasificación de demostración · puesto 3.'
) AS src
    JOIN events e ON e.title = src.event_title
    JOIN users u ON u.email = src.email
    JOIN event_registrations r ON r.event_id = e.id AND r.user_id = u.id
    WHERE NOT EXISTS (
        SELECT 1 FROM event_results er WHERE er.event_id = e.id AND er.user_id = u.id
    );

    IF EXISTS (
        SELECT 1 FROM (
SELECT 'HK-TEST-DEMO-0001' AS `order_number`, 'demo.customer01@example.test' AS `email`, NULL AS `coupon_code`, 'Aina Vega' AS `recipient_name`, '+34 600 000 101' AS `phone`, 'Calle de la Demo 1' AS `street`, 'Madrid' AS `city`, '28001' AS `postal_code`, 'Madrid' AS `province`, 'España' AS `country`, 16.50 AS `subtotal`, 0.00 AS `discount`, 4.95 AS `shipping_cost`, 21.45 AS `total`, 'DELIVERED' AS `status`, 40 AS `days_ago`
UNION ALL
SELECT 'HK-TEST-DEMO-0002', 'demo.customer02@example.test', 'HOLOKAI-TEST-10', 'Leo Soler', '+34 600 000 102', 'Calle del Pixel 2', 'Barcelona', '08001', 'Barcelona', 'España', 50.90, 5.09, 4.95, 50.76, 'DELIVERED', 35
UNION ALL
SELECT 'HK-TEST-DEMO-0003', 'demo.customer03@example.test', NULL, 'Mara Costa', '+34 600 000 103', 'Avenida del Juego 3', 'Valencia', '46001', 'Valencia', 'España', 18.90, 0.00, 4.95, 23.85, 'SHIPPED', 29
UNION ALL
SELECT 'HK-TEST-DEMO-0004', 'demo.customer04@example.test', NULL, 'Nico Ríos', '+34 600 000 104', 'Plaza de Pruebas 4', 'Sevilla', '41001', 'Sevilla', 'España', 12.90, 0.00, 4.95, 17.85, 'CANCELLED', 25
UNION ALL
SELECT 'HK-TEST-DEMO-0005', 'demo.customer05@example.test', NULL, 'Iria Lago', '+34 600 000 105', 'Calle del Dado 5', 'Bilbao', '48001', 'Bilbao', 'España', 29.70, 0.00, 4.95, 34.65, 'DELIVERED', 21
UNION ALL
SELECT 'HK-TEST-DEMO-0006', 'demo.customer06@example.test', NULL, 'Gael Mar', '+34 600 000 106', 'Paseo de Cartas 6', 'Zaragoza', '50001', 'Zaragoza', 'España', 164.80, 0.00, 0.00, 164.80, 'PREPARING', 17
UNION ALL
SELECT 'HK-TEST-DEMO-0007', 'demo.customer07@example.test', NULL, 'Noa Cruz', '+34 600 000 107', 'Calle de la Tienda 7', 'Málaga', '29001', 'Málaga', 'España', 13.80, 0.00, 4.95, 18.75, 'CONFIRMED', 13
UNION ALL
SELECT 'HK-TEST-DEMO-0008', 'demo.customer08@example.test', NULL, 'Eric Sol', '+34 600 000 108', 'Rúa de la Baraja 8', 'A Coruña', '15001', 'A Coruña', 'España', 21.90, 0.00, 4.95, 26.85, 'SHIPPED', 10
UNION ALL
SELECT 'HK-TEST-DEMO-0009', 'demo.customer01@example.test', NULL, 'Aina Vega', '+34 600 000 101', 'Calle de la Demo 1', 'Madrid', '28001', 'Madrid', 'España', 34.90, 0.00, 4.95, 39.85, 'DELIVERED', 7
UNION ALL
SELECT 'HK-TEST-DEMO-0010', 'demo.customer02@example.test', NULL, 'Leo Soler', '+34 600 000 102', 'Calle del Pixel 2', 'Barcelona', '08001', 'Barcelona', 'España', 111.90, 0.00, 0.00, 111.90, 'PENDING', 5
UNION ALL
SELECT 'HK-TEST-DEMO-0011', 'demo.customer03@example.test', NULL, 'Mara Costa', '+34 600 000 103', 'Avenida del Juego 3', 'Valencia', '46001', 'Valencia', 'España', 74.80, 0.00, 0.00, 74.80, 'PREPARING', 3
UNION ALL
SELECT 'HK-TEST-DEMO-0012', 'demo.customer04@example.test', NULL, 'Nico Ríos', '+34 600 000 104', 'Plaza de Pruebas 4', 'Sevilla', '41001', 'Sevilla', 'España', 13.00, 0.00, 4.95, 17.95, 'PENDING', 1
) AS src
        JOIN orders o ON o.order_number = src.order_number
        JOIN users u ON u.id = o.user_id
        LEFT JOIN coupons c ON c.id = o.coupon_id
        WHERE u.email <> src.email
           OR NOT (o.recipient_name <=> src.recipient_name)
           OR NOT (o.phone <=> src.phone)
           OR NOT (o.street <=> src.street)
           OR NOT (o.city <=> src.city)
           OR NOT (o.postal_code <=> src.postal_code)
           OR NOT (o.province <=> src.province)
           OR NOT (o.country <=> src.country)
           OR NOT (o.subtotal <=> src.subtotal)
           OR NOT (o.discount <=> src.discount)
           OR NOT (o.shipping_cost <=> src.shipping_cost)
           OR NOT (o.total <=> src.total)
           OR NOT (o.status <=> src.status)
           OR (src.coupon_code IS NOT NULL AND NOT (c.code <=> src.coupon_code))
           OR (src.coupon_code IS NULL AND o.coupon_id IS NOT NULL)
    ) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'A demo order number exists with different order data.';
    END IF;
    INSERT INTO orders (order_number, user_id, coupon_id, recipient_name, phone, street, city, postal_code,
                        province, country, subtotal, discount, shipping_cost, total, status, created_at)
    SELECT src.order_number, u.id, c.id, src.recipient_name, src.phone, src.street, src.city, src.postal_code,
           src.province, src.country, src.subtotal, src.discount, src.shipping_cost, src.total, src.status,
           TIMESTAMPADD(DAY, -src.days_ago, v_seed_now)
    FROM (
SELECT 'HK-TEST-DEMO-0001' AS `order_number`, 'demo.customer01@example.test' AS `email`, NULL AS `coupon_code`, 'Aina Vega' AS `recipient_name`, '+34 600 000 101' AS `phone`, 'Calle de la Demo 1' AS `street`, 'Madrid' AS `city`, '28001' AS `postal_code`, 'Madrid' AS `province`, 'España' AS `country`, 16.50 AS `subtotal`, 0.00 AS `discount`, 4.95 AS `shipping_cost`, 21.45 AS `total`, 'DELIVERED' AS `status`, 40 AS `days_ago`
UNION ALL
SELECT 'HK-TEST-DEMO-0002', 'demo.customer02@example.test', 'HOLOKAI-TEST-10', 'Leo Soler', '+34 600 000 102', 'Calle del Pixel 2', 'Barcelona', '08001', 'Barcelona', 'España', 50.90, 5.09, 4.95, 50.76, 'DELIVERED', 35
UNION ALL
SELECT 'HK-TEST-DEMO-0003', 'demo.customer03@example.test', NULL, 'Mara Costa', '+34 600 000 103', 'Avenida del Juego 3', 'Valencia', '46001', 'Valencia', 'España', 18.90, 0.00, 4.95, 23.85, 'SHIPPED', 29
UNION ALL
SELECT 'HK-TEST-DEMO-0004', 'demo.customer04@example.test', NULL, 'Nico Ríos', '+34 600 000 104', 'Plaza de Pruebas 4', 'Sevilla', '41001', 'Sevilla', 'España', 12.90, 0.00, 4.95, 17.85, 'CANCELLED', 25
UNION ALL
SELECT 'HK-TEST-DEMO-0005', 'demo.customer05@example.test', NULL, 'Iria Lago', '+34 600 000 105', 'Calle del Dado 5', 'Bilbao', '48001', 'Bilbao', 'España', 29.70, 0.00, 4.95, 34.65, 'DELIVERED', 21
UNION ALL
SELECT 'HK-TEST-DEMO-0006', 'demo.customer06@example.test', NULL, 'Gael Mar', '+34 600 000 106', 'Paseo de Cartas 6', 'Zaragoza', '50001', 'Zaragoza', 'España', 164.80, 0.00, 0.00, 164.80, 'PREPARING', 17
UNION ALL
SELECT 'HK-TEST-DEMO-0007', 'demo.customer07@example.test', NULL, 'Noa Cruz', '+34 600 000 107', 'Calle de la Tienda 7', 'Málaga', '29001', 'Málaga', 'España', 13.80, 0.00, 4.95, 18.75, 'CONFIRMED', 13
UNION ALL
SELECT 'HK-TEST-DEMO-0008', 'demo.customer08@example.test', NULL, 'Eric Sol', '+34 600 000 108', 'Rúa de la Baraja 8', 'A Coruña', '15001', 'A Coruña', 'España', 21.90, 0.00, 4.95, 26.85, 'SHIPPED', 10
UNION ALL
SELECT 'HK-TEST-DEMO-0009', 'demo.customer01@example.test', NULL, 'Aina Vega', '+34 600 000 101', 'Calle de la Demo 1', 'Madrid', '28001', 'Madrid', 'España', 34.90, 0.00, 4.95, 39.85, 'DELIVERED', 7
UNION ALL
SELECT 'HK-TEST-DEMO-0010', 'demo.customer02@example.test', NULL, 'Leo Soler', '+34 600 000 102', 'Calle del Pixel 2', 'Barcelona', '08001', 'Barcelona', 'España', 111.90, 0.00, 0.00, 111.90, 'PENDING', 5
UNION ALL
SELECT 'HK-TEST-DEMO-0011', 'demo.customer03@example.test', NULL, 'Mara Costa', '+34 600 000 103', 'Avenida del Juego 3', 'Valencia', '46001', 'Valencia', 'España', 74.80, 0.00, 0.00, 74.80, 'PREPARING', 3
UNION ALL
SELECT 'HK-TEST-DEMO-0012', 'demo.customer04@example.test', NULL, 'Nico Ríos', '+34 600 000 104', 'Plaza de Pruebas 4', 'Sevilla', '41001', 'Sevilla', 'España', 13.00, 0.00, 4.95, 17.95, 'PENDING', 1
) AS src
    JOIN users u ON u.email = src.email
    LEFT JOIN coupons c ON c.code = src.coupon_code
    WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.order_number = src.order_number);

    IF EXISTS (
        SELECT 1 FROM (
SELECT 'HK-TEST-DEMO-0001' AS `order_number`, 'HK-DEMO-PKM-003' AS `sku`, 'Mewtwo · Base Set 10' AS `product_name`, 'HK-DEMO-PKM-003' AS `product_sku`, 8.00 AS `unit_price`, 1 AS `quantity`, 8.00 AS `subtotal`
UNION ALL
SELECT 'HK-TEST-DEMO-0001', 'HK-DEMO-ACC-008', 'Fundas estándar · 100 unidades', 'HK-DEMO-ACC-008', 8.50, 1, 8.50
UNION ALL
SELECT 'HK-TEST-DEMO-0002', 'HK-DEMO-MTG-015', 'Mazo Commander · Valle de Bloomburrow', 'HK-DEMO-MTG-015', 44.90, 1, 44.90
UNION ALL
SELECT 'HK-TEST-DEMO-0002', 'HK-DEMO-ACC-009', 'Deck box estándar', 'HK-DEMO-ACC-009', 6.00, 1, 6.00
UNION ALL
SELECT 'HK-TEST-DEMO-0003', 'HK-DEMO-OP-021', 'Starter Deck · Uta', 'HK-DEMO-OP-021', 14.90, 1, 14.90
UNION ALL
SELECT 'HK-TEST-DEMO-0003', 'HK-DEMO-ACC-010', 'Set de dados contadores · 6 unidades', 'HK-DEMO-ACC-010', 4.00, 1, 4.00
UNION ALL
SELECT 'HK-TEST-DEMO-0004', 'HK-DEMO-YGO-018', 'Structure Deck · Crimson King', 'HK-DEMO-YGO-018', 12.90, 1, 12.90
UNION ALL
SELECT 'HK-TEST-DEMO-0005', 'HK-DEMO-LOR-024', 'Starter Deck · Into the Inklands', 'HK-DEMO-LOR-024', 17.90, 1, 17.90
UNION ALL
SELECT 'HK-TEST-DEMO-0005', 'HK-DEMO-LOR-025', 'Sobre · Ursula''s Return', 'HK-DEMO-LOR-025', 5.90, 2, 11.80
UNION ALL
SELECT 'HK-TEST-DEMO-0006', 'HK-DEMO-PKM-011', 'Booster Box Escarlata y Púrpura', 'HK-DEMO-PKM-011', 139.90, 1, 139.90
UNION ALL
SELECT 'HK-TEST-DEMO-0006', 'HK-DEMO-ACC-027', 'Carpeta TCG · 12 bolsillos', 'HK-DEMO-ACC-027', 24.90, 1, 24.90
UNION ALL
SELECT 'HK-TEST-DEMO-0007', 'HK-DEMO-MTG-016', 'Sobre Draft · Innistrad Remastered', 'HK-DEMO-MTG-016', 6.90, 2, 13.80
UNION ALL
SELECT 'HK-TEST-DEMO-0008', 'HK-DEMO-OP-022', 'Sobre OP-07 · 500 Years in the Future', 'HK-DEMO-OP-022', 5.50, 2, 11.00
UNION ALL
SELECT 'HK-TEST-DEMO-0008', 'HK-DEMO-ACC-029', 'Fundas mate · 100 unidades', 'HK-DEMO-ACC-029', 10.90, 1, 10.90
UNION ALL
SELECT 'HK-TEST-DEMO-0009', 'HK-DEMO-LOR-026', 'Gift Set · The First Chapter', 'HK-DEMO-LOR-026', 34.90, 1, 34.90
UNION ALL
SELECT 'HK-TEST-DEMO-0010', 'HK-DEMO-PKM-002', 'Charizard · Base Set 4', 'HK-DEMO-PKM-002', 95.00, 1, 95.00
UNION ALL
SELECT 'HK-TEST-DEMO-0010', 'HK-DEMO-ACC-028', 'Deck box premium · cierre magnético', 'HK-DEMO-ACC-028', 16.90, 1, 16.90
UNION ALL
SELECT 'HK-TEST-DEMO-0011', 'HK-DEMO-PKM-012', 'ETB Pokémon 151', 'HK-DEMO-PKM-012', 54.90, 1, 54.90
UNION ALL
SELECT 'HK-TEST-DEMO-0011', 'HK-DEMO-PKM-014', 'Carpeta Pokémon · 9 bolsillos', 'HK-DEMO-PKM-014', 19.90, 1, 19.90
UNION ALL
SELECT 'HK-TEST-DEMO-0012', 'HK-DEMO-YGO-019', 'Sobre · Phantom Nightmare', 'HK-DEMO-YGO-019', 4.50, 2, 9.00
UNION ALL
SELECT 'HK-TEST-DEMO-0012', 'HK-DEMO-ACC-010', 'Set de dados contadores · 6 unidades', 'HK-DEMO-ACC-010', 4.00, 1, 4.00
) AS src
        JOIN orders o ON o.order_number = src.order_number
        JOIN products p ON p.sku = src.sku
        JOIN order_items oi ON oi.order_id = o.id AND oi.product_id = p.id
        WHERE NOT (oi.product_name <=> src.product_name)
           OR NOT (oi.product_sku <=> src.product_sku)
           OR NOT (oi.unit_price <=> src.unit_price)
           OR NOT (oi.quantity <=> src.quantity)
           OR NOT (oi.subtotal <=> src.subtotal)
    ) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'A demo order line exists with incompatible values.';
    END IF;
    INSERT INTO order_items (order_id, product_id, product_name, product_sku, unit_price, quantity, subtotal)
    SELECT o.id, p.id, src.product_name, src.product_sku, src.unit_price, src.quantity, src.subtotal
    FROM (
SELECT 'HK-TEST-DEMO-0001' AS `order_number`, 'HK-DEMO-PKM-003' AS `sku`, 'Mewtwo · Base Set 10' AS `product_name`, 'HK-DEMO-PKM-003' AS `product_sku`, 8.00 AS `unit_price`, 1 AS `quantity`, 8.00 AS `subtotal`
UNION ALL
SELECT 'HK-TEST-DEMO-0001', 'HK-DEMO-ACC-008', 'Fundas estándar · 100 unidades', 'HK-DEMO-ACC-008', 8.50, 1, 8.50
UNION ALL
SELECT 'HK-TEST-DEMO-0002', 'HK-DEMO-MTG-015', 'Mazo Commander · Valle de Bloomburrow', 'HK-DEMO-MTG-015', 44.90, 1, 44.90
UNION ALL
SELECT 'HK-TEST-DEMO-0002', 'HK-DEMO-ACC-009', 'Deck box estándar', 'HK-DEMO-ACC-009', 6.00, 1, 6.00
UNION ALL
SELECT 'HK-TEST-DEMO-0003', 'HK-DEMO-OP-021', 'Starter Deck · Uta', 'HK-DEMO-OP-021', 14.90, 1, 14.90
UNION ALL
SELECT 'HK-TEST-DEMO-0003', 'HK-DEMO-ACC-010', 'Set de dados contadores · 6 unidades', 'HK-DEMO-ACC-010', 4.00, 1, 4.00
UNION ALL
SELECT 'HK-TEST-DEMO-0004', 'HK-DEMO-YGO-018', 'Structure Deck · Crimson King', 'HK-DEMO-YGO-018', 12.90, 1, 12.90
UNION ALL
SELECT 'HK-TEST-DEMO-0005', 'HK-DEMO-LOR-024', 'Starter Deck · Into the Inklands', 'HK-DEMO-LOR-024', 17.90, 1, 17.90
UNION ALL
SELECT 'HK-TEST-DEMO-0005', 'HK-DEMO-LOR-025', 'Sobre · Ursula''s Return', 'HK-DEMO-LOR-025', 5.90, 2, 11.80
UNION ALL
SELECT 'HK-TEST-DEMO-0006', 'HK-DEMO-PKM-011', 'Booster Box Escarlata y Púrpura', 'HK-DEMO-PKM-011', 139.90, 1, 139.90
UNION ALL
SELECT 'HK-TEST-DEMO-0006', 'HK-DEMO-ACC-027', 'Carpeta TCG · 12 bolsillos', 'HK-DEMO-ACC-027', 24.90, 1, 24.90
UNION ALL
SELECT 'HK-TEST-DEMO-0007', 'HK-DEMO-MTG-016', 'Sobre Draft · Innistrad Remastered', 'HK-DEMO-MTG-016', 6.90, 2, 13.80
UNION ALL
SELECT 'HK-TEST-DEMO-0008', 'HK-DEMO-OP-022', 'Sobre OP-07 · 500 Years in the Future', 'HK-DEMO-OP-022', 5.50, 2, 11.00
UNION ALL
SELECT 'HK-TEST-DEMO-0008', 'HK-DEMO-ACC-029', 'Fundas mate · 100 unidades', 'HK-DEMO-ACC-029', 10.90, 1, 10.90
UNION ALL
SELECT 'HK-TEST-DEMO-0009', 'HK-DEMO-LOR-026', 'Gift Set · The First Chapter', 'HK-DEMO-LOR-026', 34.90, 1, 34.90
UNION ALL
SELECT 'HK-TEST-DEMO-0010', 'HK-DEMO-PKM-002', 'Charizard · Base Set 4', 'HK-DEMO-PKM-002', 95.00, 1, 95.00
UNION ALL
SELECT 'HK-TEST-DEMO-0010', 'HK-DEMO-ACC-028', 'Deck box premium · cierre magnético', 'HK-DEMO-ACC-028', 16.90, 1, 16.90
UNION ALL
SELECT 'HK-TEST-DEMO-0011', 'HK-DEMO-PKM-012', 'ETB Pokémon 151', 'HK-DEMO-PKM-012', 54.90, 1, 54.90
UNION ALL
SELECT 'HK-TEST-DEMO-0011', 'HK-DEMO-PKM-014', 'Carpeta Pokémon · 9 bolsillos', 'HK-DEMO-PKM-014', 19.90, 1, 19.90
UNION ALL
SELECT 'HK-TEST-DEMO-0012', 'HK-DEMO-YGO-019', 'Sobre · Phantom Nightmare', 'HK-DEMO-YGO-019', 4.50, 2, 9.00
UNION ALL
SELECT 'HK-TEST-DEMO-0012', 'HK-DEMO-ACC-010', 'Set de dados contadores · 6 unidades', 'HK-DEMO-ACC-010', 4.00, 1, 4.00
) AS src
    JOIN orders o ON o.order_number = src.order_number
    JOIN products p ON p.sku = src.sku
    WHERE NOT EXISTS (SELECT 1 FROM order_items oi WHERE oi.order_id = o.id AND oi.product_id = p.id);

    IF EXISTS (
        SELECT 1 FROM (
SELECT 'HK-TEST-DEMO-0001' AS `order_number`, 'SIMULATED' AS `payment_method`, 21.45 AS `amount`, 'APPROVED' AS `status`, 'DEMO-TEST-0001' AS `transaction_reference`
UNION ALL
SELECT 'HK-TEST-DEMO-0002', 'SIMULATED', 50.76, 'APPROVED', 'DEMO-TEST-0002'
UNION ALL
SELECT 'HK-TEST-DEMO-0003', 'SIMULATED', 23.85, 'APPROVED', 'DEMO-TEST-0003'
UNION ALL
SELECT 'HK-TEST-DEMO-0004', 'SIMULATED', 17.85, 'REFUNDED', 'DEMO-TEST-0004'
UNION ALL
SELECT 'HK-TEST-DEMO-0005', 'SIMULATED', 34.65, 'APPROVED', 'DEMO-TEST-0005'
UNION ALL
SELECT 'HK-TEST-DEMO-0006', 'SIMULATED', 164.80, 'APPROVED', 'DEMO-TEST-0006'
UNION ALL
SELECT 'HK-TEST-DEMO-0007', 'SIMULATED', 18.75, 'APPROVED', 'DEMO-TEST-0007'
UNION ALL
SELECT 'HK-TEST-DEMO-0008', 'SIMULATED', 26.85, 'APPROVED', 'DEMO-TEST-0008'
UNION ALL
SELECT 'HK-TEST-DEMO-0009', 'SIMULATED', 39.85, 'APPROVED', 'DEMO-TEST-0009'
UNION ALL
SELECT 'HK-TEST-DEMO-0010', 'SIMULATED', 111.90, 'PENDING', 'DEMO-TEST-0010'
UNION ALL
SELECT 'HK-TEST-DEMO-0011', 'SIMULATED', 74.80, 'APPROVED', 'DEMO-TEST-0011'
UNION ALL
SELECT 'HK-TEST-DEMO-0012', 'SIMULATED', 17.95, 'PENDING', 'DEMO-TEST-0012'
) AS src
        JOIN payments p ON p.transaction_reference = src.transaction_reference
        JOIN orders o ON o.id = p.order_id
        WHERE o.order_number <> src.order_number
           OR NOT (p.payment_method <=> src.payment_method)
           OR NOT (p.amount <=> src.amount)
           OR NOT (p.status <=> src.status)
    ) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'A demo payment reference exists with incompatible values.';
    END IF;
    INSERT INTO payments (order_id, payment_method, amount, status, transaction_reference)
    SELECT o.id, src.payment_method, src.amount, src.status, src.transaction_reference
    FROM (
SELECT 'HK-TEST-DEMO-0001' AS `order_number`, 'SIMULATED' AS `payment_method`, 21.45 AS `amount`, 'APPROVED' AS `status`, 'DEMO-TEST-0001' AS `transaction_reference`
UNION ALL
SELECT 'HK-TEST-DEMO-0002', 'SIMULATED', 50.76, 'APPROVED', 'DEMO-TEST-0002'
UNION ALL
SELECT 'HK-TEST-DEMO-0003', 'SIMULATED', 23.85, 'APPROVED', 'DEMO-TEST-0003'
UNION ALL
SELECT 'HK-TEST-DEMO-0004', 'SIMULATED', 17.85, 'REFUNDED', 'DEMO-TEST-0004'
UNION ALL
SELECT 'HK-TEST-DEMO-0005', 'SIMULATED', 34.65, 'APPROVED', 'DEMO-TEST-0005'
UNION ALL
SELECT 'HK-TEST-DEMO-0006', 'SIMULATED', 164.80, 'APPROVED', 'DEMO-TEST-0006'
UNION ALL
SELECT 'HK-TEST-DEMO-0007', 'SIMULATED', 18.75, 'APPROVED', 'DEMO-TEST-0007'
UNION ALL
SELECT 'HK-TEST-DEMO-0008', 'SIMULATED', 26.85, 'APPROVED', 'DEMO-TEST-0008'
UNION ALL
SELECT 'HK-TEST-DEMO-0009', 'SIMULATED', 39.85, 'APPROVED', 'DEMO-TEST-0009'
UNION ALL
SELECT 'HK-TEST-DEMO-0010', 'SIMULATED', 111.90, 'PENDING', 'DEMO-TEST-0010'
UNION ALL
SELECT 'HK-TEST-DEMO-0011', 'SIMULATED', 74.80, 'APPROVED', 'DEMO-TEST-0011'
UNION ALL
SELECT 'HK-TEST-DEMO-0012', 'SIMULATED', 17.95, 'PENDING', 'DEMO-TEST-0012'
) AS src
    JOIN orders o ON o.order_number = src.order_number
    WHERE NOT EXISTS (SELECT 1 FROM payments p WHERE p.transaction_reference = src.transaction_reference);

    INSERT INTO coupon_redemptions (coupon_id, user_id, order_id, discount_applied)
    SELECT c.id, u.id, o.id, src.discount_applied
    FROM (
SELECT 'HOLOKAI-TEST-10' AS `coupon_code`, 'demo.customer02@example.test' AS `email`, 'HK-TEST-DEMO-0002' AS `order_number`, 5.09 AS `discount_applied`
) AS src
    JOIN coupons c ON c.code = src.coupon_code
    JOIN users u ON u.email = src.email
    JOIN orders o ON o.order_number = src.order_number
    WHERE NOT EXISTS (SELECT 1 FROM coupon_redemptions cr WHERE cr.order_id = o.id);
    UPDATE coupons c
    SET c.used_count = (SELECT COUNT(*) FROM coupon_redemptions cr WHERE cr.coupon_id = c.id)
    WHERE c.code = 'HOLOKAI-TEST-10';

    INSERT INTO stock_movements (product_id, user_id, movement_type, quantity, previous_stock, new_stock, reason)
    SELECT p.id, CASE WHEN src.movement_type = 'ENTRY' THEN v_admin_id ELSE NULL END,
           src.movement_type, src.quantity, src.previous_stock, src.new_stock, src.reason
    FROM (
SELECT 'HK-DEMO-PKM-001' AS `sku`, 'ENTRY' AS `movement_type`, 20 AS `quantity`, 0 AS `previous_stock`, 20 AS `new_stock`, 'Carga inicial del catálogo de demostración en holokai_test' AS `reason`
UNION ALL
SELECT 'HK-DEMO-PKM-002', 'ENTRY', 2, 0, 2, 'Carga inicial del catálogo de demostración en holokai_test'
UNION ALL
SELECT 'HK-DEMO-PKM-003', 'ENTRY', 8, 0, 8, 'Carga inicial del catálogo de demostración en holokai_test'
UNION ALL
SELECT 'HK-DEMO-PKM-004', 'ENTRY', 24, 0, 24, 'Carga inicial del catálogo de demostración en holokai_test'
UNION ALL
SELECT 'HK-DEMO-MTG-005', 'ENTRY', 4, 0, 4, 'Carga inicial del catálogo de demostración en holokai_test'
UNION ALL
SELECT 'HK-DEMO-YGO-006', 'ENTRY', 18, 0, 18, 'Carga inicial del catálogo de demostración en holokai_test'
UNION ALL
SELECT 'HK-DEMO-OP-007', 'ENTRY', 16, 0, 16, 'Carga inicial del catálogo de demostración en holokai_test'
UNION ALL
SELECT 'HK-DEMO-ACC-008', 'ENTRY', 30, 0, 30, 'Carga inicial del catálogo de demostración en holokai_test'
UNION ALL
SELECT 'HK-DEMO-ACC-009', 'ENTRY', 15, 0, 15, 'Carga inicial del catálogo de demostración en holokai_test'
UNION ALL
SELECT 'HK-DEMO-ACC-010', 'ENTRY', 22, 0, 22, 'Carga inicial del catálogo de demostración en holokai_test'
UNION ALL
SELECT 'HK-DEMO-PKM-011', 'ENTRY', 8, 0, 8, 'Carga inicial del catálogo de demostración en holokai_test'
UNION ALL
SELECT 'HK-DEMO-PKM-012', 'ENTRY', 7, 0, 7, 'Carga inicial del catálogo de demostración en holokai_test'
UNION ALL
SELECT 'HK-DEMO-PKM-013', 'ENTRY', 5, 0, 5, 'Carga inicial del catálogo de demostración en holokai_test'
UNION ALL
SELECT 'HK-DEMO-PKM-014', 'ENTRY', 12, 0, 12, 'Carga inicial del catálogo de demostración en holokai_test'
UNION ALL
SELECT 'HK-DEMO-MTG-015', 'ENTRY', 6, 0, 6, 'Carga inicial del catálogo de demostración en holokai_test'
UNION ALL
SELECT 'HK-DEMO-MTG-016', 'ENTRY', 20, 0, 20, 'Carga inicial del catálogo de demostración en holokai_test'
UNION ALL
SELECT 'HK-DEMO-MTG-017', 'ENTRY', 5, 0, 5, 'Carga inicial del catálogo de demostración en holokai_test'
UNION ALL
SELECT 'HK-DEMO-YGO-018', 'ENTRY', 9, 0, 9, 'Carga inicial del catálogo de demostración en holokai_test'
UNION ALL
SELECT 'HK-DEMO-YGO-019', 'ENTRY', 23, 0, 23, 'Carga inicial del catálogo de demostración en holokai_test'
UNION ALL
SELECT 'HK-DEMO-YGO-020', 'ENTRY', 4, 0, 4, 'Carga inicial del catálogo de demostración en holokai_test'
UNION ALL
SELECT 'HK-DEMO-OP-021', 'ENTRY', 10, 0, 10, 'Carga inicial del catálogo de demostración en holokai_test'
UNION ALL
SELECT 'HK-DEMO-OP-022', 'ENTRY', 26, 0, 26, 'Carga inicial del catálogo de demostración en holokai_test'
UNION ALL
SELECT 'HK-DEMO-OP-023', 'ENTRY', 8, 0, 8, 'Carga inicial del catálogo de demostración en holokai_test'
UNION ALL
SELECT 'HK-DEMO-LOR-024', 'ENTRY', 8, 0, 8, 'Carga inicial del catálogo de demostración en holokai_test'
UNION ALL
SELECT 'HK-DEMO-LOR-025', 'ENTRY', 24, 0, 24, 'Carga inicial del catálogo de demostración en holokai_test'
UNION ALL
SELECT 'HK-DEMO-LOR-026', 'ENTRY', 4, 0, 4, 'Carga inicial del catálogo de demostración en holokai_test'
UNION ALL
SELECT 'HK-DEMO-ACC-027', 'ENTRY', 9, 0, 9, 'Carga inicial del catálogo de demostración en holokai_test'
UNION ALL
SELECT 'HK-DEMO-ACC-028', 'ENTRY', 11, 0, 11, 'Carga inicial del catálogo de demostración en holokai_test'
UNION ALL
SELECT 'HK-DEMO-ACC-029', 'ENTRY', 18, 0, 18, 'Carga inicial del catálogo de demostración en holokai_test'
UNION ALL
SELECT 'HK-DEMO-PKM-003', 'SALE', 1, 8, 7, 'Pedido HK-TEST-DEMO-0001'
UNION ALL
SELECT 'HK-DEMO-ACC-008', 'SALE', 1, 30, 29, 'Pedido HK-TEST-DEMO-0001'
UNION ALL
SELECT 'HK-DEMO-MTG-015', 'SALE', 1, 6, 5, 'Pedido HK-TEST-DEMO-0002'
UNION ALL
SELECT 'HK-DEMO-ACC-009', 'SALE', 1, 15, 14, 'Pedido HK-TEST-DEMO-0002'
UNION ALL
SELECT 'HK-DEMO-OP-021', 'SALE', 1, 10, 9, 'Pedido HK-TEST-DEMO-0003'
UNION ALL
SELECT 'HK-DEMO-ACC-010', 'SALE', 1, 22, 21, 'Pedido HK-TEST-DEMO-0003'
UNION ALL
SELECT 'HK-DEMO-LOR-024', 'SALE', 1, 8, 7, 'Pedido HK-TEST-DEMO-0005'
UNION ALL
SELECT 'HK-DEMO-LOR-025', 'SALE', 2, 24, 22, 'Pedido HK-TEST-DEMO-0005'
UNION ALL
SELECT 'HK-DEMO-PKM-011', 'SALE', 1, 8, 7, 'Pedido HK-TEST-DEMO-0006'
UNION ALL
SELECT 'HK-DEMO-ACC-027', 'SALE', 1, 9, 8, 'Pedido HK-TEST-DEMO-0006'
UNION ALL
SELECT 'HK-DEMO-MTG-016', 'SALE', 2, 20, 18, 'Pedido HK-TEST-DEMO-0007'
UNION ALL
SELECT 'HK-DEMO-OP-022', 'SALE', 2, 26, 24, 'Pedido HK-TEST-DEMO-0008'
UNION ALL
SELECT 'HK-DEMO-ACC-029', 'SALE', 1, 18, 17, 'Pedido HK-TEST-DEMO-0008'
UNION ALL
SELECT 'HK-DEMO-LOR-026', 'SALE', 1, 4, 3, 'Pedido HK-TEST-DEMO-0009'
UNION ALL
SELECT 'HK-DEMO-PKM-002', 'SALE', 1, 2, 1, 'Pedido HK-TEST-DEMO-0010'
UNION ALL
SELECT 'HK-DEMO-ACC-028', 'SALE', 1, 11, 10, 'Pedido HK-TEST-DEMO-0010'
UNION ALL
SELECT 'HK-DEMO-PKM-012', 'SALE', 1, 7, 6, 'Pedido HK-TEST-DEMO-0011'
UNION ALL
SELECT 'HK-DEMO-PKM-014', 'SALE', 1, 12, 11, 'Pedido HK-TEST-DEMO-0011'
UNION ALL
SELECT 'HK-DEMO-YGO-019', 'SALE', 2, 23, 21, 'Pedido HK-TEST-DEMO-0012'
UNION ALL
SELECT 'HK-DEMO-ACC-010', 'SALE', 1, 21, 20, 'Pedido HK-TEST-DEMO-0012'
) AS src
    JOIN products p ON p.sku = src.sku
    WHERE NOT EXISTS (
        SELECT 1 FROM stock_movements sm
        WHERE sm.product_id = p.id AND sm.movement_type = src.movement_type AND sm.reason = src.reason
    );

    SELECT COUNT(*) INTO v_conflict_count FROM (
        SELECT c.name FROM categories c WHERE c.name IN (
            'Pokémon TCG','Magic: The Gathering','Yu-Gi-Oh! TCG','One Piece Card Game','Disney Lorcana','Accesorios TCG'
        )
    ) AS demo_categories;
    IF v_conflict_count <> 6 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Demo category count mismatch.'; END IF;

    SELECT COUNT(*) INTO v_conflict_count FROM products WHERE sku LIKE 'HK-DEMO-%';
    IF v_conflict_count <> 29 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Demo product count mismatch.'; END IF;
    SELECT COUNT(*) INTO v_conflict_count FROM product_images i JOIN products p ON p.id=i.product_id WHERE p.sku IN ('HK-DEMO-PKM-001','HK-DEMO-PKM-002');
    IF v_conflict_count <> 2 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Demo image count mismatch.'; END IF;
    SELECT COUNT(*) INTO v_conflict_count FROM users WHERE email LIKE 'demo.customer%@example.test';
    IF v_conflict_count <> 8 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Demo customer count mismatch.'; END IF;
    SELECT COUNT(*) INTO v_conflict_count FROM addresses a JOIN users u ON u.id=a.user_id WHERE u.email LIKE 'demo.customer%@example.test';
    IF v_conflict_count <> 8 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Demo address count mismatch.'; END IF;
    SELECT COUNT(*) INTO v_conflict_count FROM events WHERE title LIKE 'HOLOKAI Demo ·%';
    IF v_conflict_count <> 5 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Demo event count mismatch.'; END IF;
    SELECT COUNT(*) INTO v_conflict_count FROM event_registrations r JOIN events e ON e.id=r.event_id WHERE e.title LIKE 'HOLOKAI Demo ·%';
    IF v_conflict_count <> 6 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Demo registration count mismatch.'; END IF;
    SELECT COUNT(*) INTO v_conflict_count FROM event_results r JOIN events e ON e.id=r.event_id WHERE e.title LIKE 'HOLOKAI Demo ·%';
    IF v_conflict_count <> 6 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Demo result count mismatch.'; END IF;
    SELECT COUNT(*) INTO v_conflict_count FROM orders WHERE order_number LIKE 'HK-TEST-DEMO-%';
    IF v_conflict_count <> 12 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Demo order count mismatch.'; END IF;
    SELECT COUNT(*) INTO v_conflict_count FROM order_items oi JOIN orders o ON o.id=oi.order_id WHERE o.order_number LIKE 'HK-TEST-DEMO-%';
    IF v_conflict_count <> 21 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Demo order-line count mismatch.'; END IF;
    SELECT COUNT(*) INTO v_conflict_count FROM payments p JOIN orders o ON o.id=p.order_id WHERE o.order_number LIKE 'HK-TEST-DEMO-%';
    IF v_conflict_count <> 12 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Demo payment count mismatch.'; END IF;
    SELECT COUNT(*) INTO v_conflict_count FROM coupon_redemptions cr JOIN orders o ON o.id=cr.order_id WHERE o.order_number LIKE 'HK-TEST-DEMO-%';
    IF v_conflict_count <> 1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Demo coupon-redemption count mismatch.'; END IF;
    SELECT COUNT(*) INTO v_conflict_count FROM stock_movements sm WHERE sm.reason = 'Carga inicial del catálogo de demostración en holokai_test' OR sm.reason LIKE 'Pedido HK-TEST-DEMO-%';
    IF v_conflict_count <> 49 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Demo stock-movement count mismatch.'; END IF;

    IF EXISTS (
        SELECT 1 FROM orders o
        JOIN (SELECT order_id, SUM(subtotal) AS line_total FROM order_items GROUP BY order_id) lines ON lines.order_id=o.id
        WHERE o.order_number LIKE 'HK-TEST-DEMO-%'
          AND (o.subtotal <> lines.line_total OR o.total <> o.subtotal - o.discount + o.shipping_cost)
    ) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Order totals do not reconcile with lines/discount/shipping.';
    END IF;
    IF EXISTS (
        SELECT 1 FROM payments p JOIN orders o ON o.id=p.order_id
        WHERE o.order_number LIKE 'HK-TEST-DEMO-%' AND p.amount <> o.total
    ) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Payment amount differs from its order total.';
    END IF;

    COMMIT;
END$$
DELIMITER ;

CALL holokai_test.import_demo_data();
DROP PROCEDURE IF EXISTS holokai_test.import_demo_data;
SET @holokai_demo_password_hash = NULL;

-- Read-only post-import summary.
SELECT COUNT(*) AS demo_categories FROM categories WHERE name IN ('Pokémon TCG','Magic: The Gathering','Yu-Gi-Oh! TCG','One Piece Card Game','Disney Lorcana','Accesorios TCG');
SELECT COUNT(*) AS demo_products FROM products WHERE sku LIKE 'HK-DEMO-%';
SELECT COUNT(*) AS demo_events FROM events WHERE title LIKE 'HOLOKAI Demo ·%';
SELECT COUNT(*) AS demo_results FROM event_results r JOIN events e ON e.id=r.event_id WHERE e.title LIKE 'HOLOKAI Demo ·%';
SELECT COUNT(*) AS demo_orders FROM orders WHERE order_number LIKE 'HK-TEST-DEMO-%';
SELECT o.order_number, o.subtotal, line_totals.line_total, o.discount, o.shipping_cost, o.total,
       (o.subtotal - o.discount + o.shipping_cost) AS calculated_total,
       CASE WHEN o.subtotal = line_totals.line_total AND o.total = o.subtotal - o.discount + o.shipping_cost THEN 'OK' ELSE 'ERROR' END AS check_result
FROM orders o
JOIN (SELECT order_id, SUM(subtotal) AS line_total FROM order_items GROUP BY order_id) line_totals ON line_totals.order_id=o.id
WHERE o.order_number LIKE 'HK-TEST-DEMO-%'
ORDER BY o.order_number;
