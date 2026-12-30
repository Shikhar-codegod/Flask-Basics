# GrizlyBlogs

A blogging web app built with Flask, deployed on AWS EC2 with Gunicorn, Nginx and HTTPS.

**Live site:** https://grizlyblogs.duckdns.org

## Features

- Register, log in and log out, with "remember me"
- Password reset by email (link valid for 30 minutes)
- Create, read, update and delete posts (only the author can edit or delete)
- Profile page with picture upload (`.jpg` or `.png`)
- Paginated home page and per-user post pages
- Custom 403, 404 and 500 error pages
- Hashed passwords (bcrypt) and CSRF protection

## Tech stack

| Layer | Tools |
|---|---|
| Backend | Python, Flask, Flask-SQLAlchemy, Flask-Login, Flask-WTF, Flask-Mail |
| Database | SQLite |
| Frontend | Jinja2 templates, Bootstrap 4 |
| Server | Ubuntu on AWS EC2, Gunicorn, Nginx, Certbot |

## Project structure

```
├── flaskblog/
│   ├── __init__.py      # app factory and extensions
│   ├── config.py        # settings from environment variables
│   ├── models.py        # User and Post
│   ├── main/            # home and about
│   ├── users/           # accounts and password reset
│   ├── posts/           # post CRUD
│   ├── errors/          # error handlers
│   ├── templates/
│   └── static/          # CSS and profile pictures
├── init_db.py           # creates the database tables
├── run.py               # entry point
└── requirements.txt
```

## Environment variables

| Name | Purpose |
|---|---|
| `SECRET_KEY` | Signs sessions and reset tokens. Always set your own |
| `SQLALCHEMY_DATABASE_URI` | Database URL (default `sqlite:///site.db`) |
| `EMAIL_USER` | Gmail address that sends reset emails |
| `EMAIL_PASS` | Gmail app password |
| `MAIL_SERVER`, `MAIL_PORT`, `MAIL_USE_TLS` | Optional, default to Gmail |
| `FLASK_DEBUG` | Keep `false` in production |

Never commit real values. The app does not load `.env` files by itself, so export the variables in your shell.

## Run locally

Needs Python 3.10 or newer.

```bash
git clone https://github.com/Shikhar-codegod/Flask-Basics.git
cd Flask-Basics
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
export SECRET_KEY=dev-only      # PowerShell: $env:SECRET_KEY="dev-only"
python init_db.py
python run.py
```

Open http://localhost:5000.

## Deploy on AWS EC2

### 1. Server

- Ubuntu `t3.micro`, 20 GB gp3 disk, with an Elastic IP
- Security group: ports 80 and 443 open to all; port 22 limited to your IP or the EC2 Instance Connect prefix list
- A domain (for example from DuckDNS) pointing to the Elastic IP

### 2. Install

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3-venv python3-pip nginx git certbot python3-certbot-nginx
git clone https://github.com/Shikhar-codegod/Flask-Basics.git flaskblog-project
cd flaskblog-project
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Secrets and database

Create `/etc/flaskblog.env` with `sudo nano`:

```
SECRET_KEY=your-long-random-key
SQLALCHEMY_DATABASE_URI=sqlite:////home/ubuntu/flaskblog-project/site.db
EMAIL_USER=you@gmail.com
EMAIL_PASS=yourapppassword
```

```bash
sudo chown ubuntu /etc/flaskblog.env && chmod 600 /etc/flaskblog.env
set -a; source /etc/flaskblog.env; set +a
python init_db.py
```

### 4. Gunicorn service

`/etc/systemd/system/flaskblog.service`:

```ini
[Unit]
Description=Flaskblog
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/flaskblog-project
EnvironmentFile=/etc/flaskblog.env
ExecStart=/home/ubuntu/flaskblog-project/venv/bin/gunicorn --workers 2 --bind 127.0.0.1:8000 run:app
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now flaskblog
```

### 5. Nginx

`/etc/nginx/sites-available/flaskblog`:

```nginx
server {
    listen 80;
    server_name grizlyblogs.duckdns.org;
    client_max_body_size 20M;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Forwarded-Host $host;
    }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/flaskblog /etc/nginx/sites-enabled/
sudo rm /etc/nginx/sites-enabled/default
sudo nginx -t && sudo systemctl restart nginx
```

### 6. HTTPS

```bash
sudo certbot --nginx -d grizlyblogs.duckdns.org
sudo certbot renew --dry-run
```

Then reject unknown hostnames, which protects reset links:

```bash
sudo tee /etc/nginx/conf.d/reject.conf > /dev/null <<'CONF'
server {
    listen 80 default_server;
    listen 443 ssl default_server;
    ssl_reject_handshake on;
    return 444;
}
CONF
sudo nginx -t && sudo systemctl reload nginx
```

## Maintenance

Update the live site after pushing changes:

```bash
cd ~/flaskblog-project && git pull
source venv/bin/activate && pip install -r requirements.txt
sudo systemctl restart flaskblog
```

Posts and pictures live only on the server, so take EBS snapshots regularly. Watch your AWS billing, and release the Elastic IP if you delete the server.

## Troubleshooting

| Problem | Check |
|---|---|
| 502 Bad Gateway | `sudo journalctl -u flaskblog -n 30 --no-pager` |
| 413 Request Entity Too Large | Raise `client_max_body_size` in Nginx |
| SSH times out | Security group rule for port 22, or your network |
| Site not reachable over HTTPS | Port 443 rule, DNS record and `sudo certbot certificates` |
regular commits from now
to make reflect the changes made
cd ~/flaskblog-project && git pull
sudo systemctl restart flaskblog
