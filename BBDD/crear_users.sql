CREATE USER IF NOT EXISTS 'holokai_api'@'localhost'
IDENTIFIED BY 'holokai';

ALTER USER 'holokai_api'@'localhost'
IDENTIFIED BY 'holokai';

GRANT ALL PRIVILEGES ON holokai.*
TO 'holokai_api'@'localhost';


CREATE USER IF NOT EXISTS 'holokai_api'@'127.0.0.1'
IDENTIFIED BY 'holokai';

ALTER USER 'holokai_api'@'127.0.0.1'
IDENTIFIED BY 'holokai';

GRANT ALL PRIVILEGES ON holokai.*
TO 'holokai_api'@'127.0.0.1';