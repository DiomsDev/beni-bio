#!/bin/sh
# Donne à l'utilisateur de l'application le droit de créer les bases « test_* »
# utilisées par `python manage.py test`. Exécuté une seule fois, à la création du volume MySQL.
mysql -uroot -p"$MYSQL_ROOT_PASSWORD" -e "GRANT ALL PRIVILEGES ON \`test\\_%\`.* TO '$MYSQL_USER'@'%'; FLUSH PRIVILEGES;"
