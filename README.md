# 🌐 Web Application Stack

[← Back to Area57 Homelab](https://github.com/Paul-Kurenkov/area57-homelab)

Полноценный веб-стек для развертывания сайтов с поддержкой PHP и Python (Flask), подключением к базе данных MariaDB (с репликацией) и защитой трафика через TLS.

## 🏗️ Архитектура

Проект состоит из двух веб-узлов (**tokyo** и **rome**), которые обращаются к основной базе данных на **tokyo**. База на **rome** является репликой (read-only).

| Узел | IP-адрес | Роль |
| :--- | :--- | :--- |
| **tokyo** | `192.168.15.222` | Nginx, Flask, MariaDB Primary (Master) |
| **rome** | `192.168.15.223` | Nginx, Flask, MariaDB Replica (Slave) |

### Схема потоков

```mermaid
graph TD
    Browser[Браузер] -->|HTTPS :443| NginxTokyo[Nginx tokyo]
    Browser -->|HTTPS :443| NginxRome[Nginx rome]
    
    NginxTokyo -->|Proxy :5000| FlaskTokyo[Flask tokyo]
    NginxRome -->|Proxy :5000| FlaskRome[Flask rome]
    
    FlaskTokyo -->|MariaDB TLS :3306| DB[(MariaDB Primary tokyo)]
    FlaskRome -->|MariaDB TLS :3306| DB
    
    DB -->|Репликация TLS| DBReplica[(MariaDB Replica rome)]
```

## 🚀 Развертывание
### 1. Установка Nginx и PHP (на обоих узлах)

```bash

sudo apt update
sudo apt install nginx php8.1-fpm -y
```

### 2. Настройка Flask-приложения (на обоих узлах)

Создаем каталог для приложения:
```bash

sudo mkdir -p /opt/site-app
sudo useradd --system --no-create-home --shell /usr/sbin/nologin siteapp
```

Создаем службу systemd (/etc/systemd/system/site-app.service):
```ini

[Unit]
Description=Flask Web App
After=network.target

[Service]
User=siteapp
Group=siteapp
WorkingDirectory=/opt/site-app
ExecStart=/usr/bin/python3 /opt/site-app/app.py
Restart=on-failure
RestartSec=3

[Install]
WantedBy=multi-user.target
```

Запускаем:
```bash

sudo systemctl daemon-reload
sudo systemctl enable --now site-app
```

### 3. Настройка Nginx (на обоих узлах)

Конфиг сайта (/etc/nginx/sites-available/site1):
```nginx

server {
    listen 80;
    server_name site1.example.com;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl;
    server_name site1.example.com;

    ssl_certificate /etc/nginx/ssl/site1.crt;
    ssl_certificate_key /etc/nginx/ssl/site1.key;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 4. Настройка MariaDB (на tokyo — Primary)

Устанавливаем MariaDB:
```bash

sudo apt install mariadb-server -y
```

Настраиваем /etc/mysql/mariadb.conf.d/50-server.cnf (секция [mysqld]):
```ini

server-id = 222
log_bin = /var/log/mysql/mariadb-bin
binlog_format = ROW
bind-address = 192.168.15.222
ssl_ca = /etc/mysql/ssl/ca.crt
ssl_cert = /etc/mysql/ssl/server.crt
ssl_key = /etc/mysql/ssl/server.key
``

Создаем пользователя для репликации:
```sql

CREATE USER 'replicator'@'192.168.15.223' IDENTIFIED BY 'YOUR_PASSWORD' REQUIRE SSL;
GRANT REPLICATION SLAVE ON *.* TO 'replicator'@'192.168.15.223';
```

### 5. Настройка MariaDB (на rome — Replica)

Настраиваем 50-server.cnf:
```ini

server-id = 223
log_bin = /var/log/mysql/mariadb-bin
binlog_format = ROW
read_only = ON
ssl_ca = /etc/mysql/ssl/ca.crt
ssl_cert = /etc/mysql/ssl/server.crt
ssl_key = /etc/mysql/ssl/server.key
```

Запускаем репликацию (команда на rome):
```sql

CHANGE MASTER TO
  MASTER_HOST='192.168.15.222',
  MASTER_USER='replicator',
  MASTER_PASSWORD='YOUR_PASSWORD',
  MASTER_SSL=1,
  MASTER_SSL_CA='/etc/mysql/ssl/ca.crt';
START SLAVE;
```

## 🔧 Troubleshooting
Ошибка репликации: "Slave_IO_Running: Connecting"

Проверь:

    Пользователь replicator создан с правильным хостом (192.168.15.223).

    Сертификаты TLS валидны и пути к ним верные.

    На Primary открыт порт 3306 для IP реплики (через firewall).

Flask не подключается к базе

Убедись, что в конфиге Flask (/etc/site-app/db.conf) указан правильный хост (Primary, а не локальный) и пароль. Проверь, что MariaDB слушает не только 127.0.0.1, а bind-address = 192.168.15.222.
📁 Структура репозитория
```text

├── README.md
├── flask_app/
│   ├── app.py
│   └── site-app.service
├── nginx/
│   └── site1
└── mariadb/
    ├── 50-server.cnf
    └── replication.sql
```

## 📄 Лицензия

MIT
