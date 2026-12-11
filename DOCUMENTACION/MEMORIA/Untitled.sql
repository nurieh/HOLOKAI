CREATE USER 'holokai_api'@'localhost'
IDENTIFIED BY 'Holokai_API';

GRANT ALL PRIVILEGES ON holokai.*
TO 'holokai_api'@'localhost';