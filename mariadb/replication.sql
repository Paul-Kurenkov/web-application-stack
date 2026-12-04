-- Настройка репликации на Replica (rome)
CHANGE MASTER TO
  MASTER_HOST='192.168.15.222',
  MASTER_USER='replicator',
  MASTER_PASSWORD='YOUR_PASSWORD',
  MASTER_SSL=1,
  MASTER_SSL_CA='/etc/mysql/ssl/ca.crt';

START SLAVE;

-- Проверка статуса
SHOW REPLICA STATUS\G
