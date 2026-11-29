# Сайт «Точное время (NTP Россия) + Погода»

weather-ntp-site/
├── app.py
├── requirements.txt
├── templates/
│   └── index.html
├── static/
│   ├── style.css            # + медиа-запросы
│   ├── script.js
│   ├── robots.txt           # новый
│   └── sitemap.xml          # новый
├── nginx.conf
├── weather-ntp.service
└── README.md                # можно обновить, упомянув robots/sitemap


Проект предоставляет веб-страницу с отображением точного времени, получаемого с российских NTP-серверов (ntp1.vniiftri.ru и др.), и прогноза погоды через Open‑Meteo. Бэкенд написан на Flask, фронтенд адаптивен.

## Требования к серверу
- Ubuntu 22.04 / Debian 11+
- Python 3.9+
- Nginx
- Доступ в интернет (для NTP, API погоды, Let's Encrypt)

## Быстрая установка (все команды от root)

### 1. Клонируем/создаём проект
```bash
mkdir -p /opt/weather-ntp-site
cd /opt/weather-ntp-site
# Поместите сюда все файлы из архива (app.py, requirements.txt, templates/, static/)


#  2. Устанавливаем зависимости Python
```
apt update && apt install -y python3-pip python3-venv nginx certbot python3-certbot-nginx
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
deactivate ```

# 3. Настройка systemd (автозапуск бэкенда)

Скопируйте weather-ntp.service в /etc/systemd/system/ и отредактируйте пути.
```
systemctl daemon-reload
systemctl enable weather-ntp.service
systemctl start weather-ntp.service
```


# 4. Настройка nginx
    Замените your-domain.com на реальный домен.
    В nginx.conf укажите правильный путь к папке static.
    Скопируйте конфиг:
```
cp nginx.conf /etc/nginx/sites-available/weather-ntp
ln -s /etc/nginx/sites-available/weather-ntp /etc/nginx/sites-enabled/
nginx -t && systemctl reload nginx
```


# 5. Получение SSL-сертификата (Let's Encrypt с автопродлением)

```
certbot --nginx -d your-domain.com --non-interactive --agree-tos --email admin@your-domain.com
```
Автопродление настроится автоматически (certbot добавит cron/systemd timer).