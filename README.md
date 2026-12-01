# Website Portofóliu Pessoál (Python Django + MySQL)

Website portofóliu ho **frontend** ba visitante no **painel administrasaun** (`/painel/`), hotu iha Lia-Tetum.
Database: **SQLite** (default, la presiza instala) ka **MySQL** (`db_portfolio`, opsionál). Frontend: Bootstrap 5, Bootstrap Icons, Poppins.

## 1. Rekizitu
- Python 3.10 ka liu (rekomenda 3.12)
- MySQL Server la presiza (SQLite default). Uza de'it se hakarak MySQL.
- Git (ba deployment)

## 2. Instalasaun lokál

```bash
# 1) Kria virtual environment
python -m venv envi
envi\Scripts\activate          # Windows
# source envi/bin/activate     # macOS / Linux

# 2) Instala pakote
pip install -r requirements.txt

# 3) Kria ficheiru .env husi modelu
copy .env.example .env         # Windows   (macOS/Linux: cp .env.example .env)
# Hadia .env: SECRET_KEY (SQLite la presiza DB_USER/DB_PASSWORD)

# 4) (Opsionál) Se uza MySQL: DB_ENGINE=mysql iha .env, hasai '#' iha requirements.txt, kria db_portfolio

# 5) Migrations
python manage.py migrate

# 6) Hatama dadus ezemplu (opsionál)
python manage.py seed_data

# 7) Kria administradór (login ba painel)
python manage.py createsuperuser

# 8) Run server
python manage.py runserver
```

- Website: http://127.0.0.1:8000/
- Painel administrasaun: http://127.0.0.1:8000/painel/

### Problema instalasaun `mysqlclient`
- **Windows**: se `pip install mysqlclient` falla, instala versaun wheel ne'ebé kompatível ho ita nia Python, ka uza Python 3.12 ho `pip install --upgrade pip` uluk.
- **Ubuntu/Debian**: `sudo apt install python3-dev default-libmysqlclient-dev build-essential pkg-config`
- **macOS**: `brew install mysql pkg-config`

## 3. Oinsá uza painel
1. Loke `/painel/login/` no tama ho administradór.
2. Hatama **Perfil** uluk (naran, foto, kontaktu). Website uza perfil primeiru.
3. Hatama Edukasaun, Abilidade, Projetu (ho foto) no Esperiénsia.
4. Haree Mensajen husi visitante iha menu **Mensajen**; marka nu'udar lee ka hamoos.
5. Menu Esperiénsia (opsionál) sempre hatudu; se mamuk, pájina hatudu mensajen "seidauk iha esperiénsia".

Íkonu abilidade uza naran husi Bootstrap Icons (https://icons.getbootstrap.com), ezemplu `bi-database`.

## 4. Teste otomátiku
```bash
python manage.py test portfolio
```
Teste hamutuk 15: pájina públiku, formuláriu kontaktu (inklui anti-spam), login/logout, proteje painel, CRUD, upload foto, mensajen.

## 5. Estrutura projetu
```
personal_portfolio/
├── config/            (settings, urls, wsgi, asgi)
├── portfolio/         (models, views, forms, admin, dashboard_*, migrations, tests)
├── templates/portfolio/ (+ dashboard/)
├── static/            (css, js, images, vendor/ = Bootstrap + Icons lokál, la presiza internet)
├── media/perfil/      (profile.jpg = foto perfil)
├── envi/              (virtualenv: python -m venv envi)
├── schema/db_portfolio.sql
├── manage.py, requirements.txt, build.sh, render.yaml
└── .env.example, .gitignore
```
Atu troka foto perfil: loke `/painel/` > Perfil > upload foto foun. Se la iha foto, website uza `static/images/profile.jpg`.

### Seksaun portofóliu
Home (hero, estatístika, servisu, abilidade, projetu, edukasaun, esperiénsia, sertifikadu, CTA), About Me (biografia, kontaktu, download CV), Education, Skills (kategoria + nivel mediu), Projects (filtru teknolojia), Experience, Certificates, Contact.
Painel `/painel/` jere: Perfil (inklui CV PDF, WhatsApp, Facebook, Instagram), Edukasaun, Servisu, Abilidade, Projetu, Sertifikadu, Esperiénsia, Mensajen.

### Upgrade husi versaun antigu
Database antigu bele uza nafatin: run `python manage.py migrate` (migrasaun `0002_portfolio_lengkap` aumenta kampu foun no tabela Servisu no Sertifikadu).

## 6. Deployment (GitHub + Render)

### a) GitHub
```bash
git init
git add .
git commit -m "Portofóliu pessoál Django"
git branch -M main
git remote add origin https://github.com/NARAN/REPO.git
git push -u origin main
```
`.env` la tama ba GitHub (iha `.gitignore`).

### b) MySQL externa
Render la fó database MySQL ba plano gratuita, entaun tenki uza MySQL iha fatin seluk
(ezemplu provedór cloud MySQL ne'ebé iha plano gratuita ka hosting ho MySQL). Verifika kondisaun plano ne'e iha website provedór antes hili,
tanba oferta bele muda. Hili provedór ne'ebé fó **host, porta, naran database, user, password** no (se presiza) sertifikadu SSL.

### c) Render
1. Render → New → **Web Service** → konekta repositóriu GitHub.
2. Build Command: `./build.sh`  |  Start Command: `gunicorn config.wsgi:application`
   (ka uza `render.yaml` ne'ebé iha ona.)
3. Environment Variables:
   `SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS=.onrender.com`, `CSRF_TRUSTED_ORIGINS=https://*.onrender.com`,
   `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`, `DB_SSL_CA` (se presiza), `SERVE_MEDIA=True`.
4. Bainhira deploy remata, kria administradór liuhosi **Shell** Render: `python manage.py createsuperuser`.

### d) Static no Media
- **Static** (CSS/JS): WhiteNoise fó automátiku, `collectstatic` run iha `build.sh`.
- **Media** (foto upload): iha plano gratuita Render, ficheiru lokál bele lakon bainhira server restart.
  Ba produsaun, uza *persistent disk* (Render, planu selu) ka storage externu (S3/Cloudinary).
  Foto sira hotu simu husi `MEDIA_ROOT` (`media/`).

## 7. Seguransa
- Painel hotu proteje ho login (`LoginRequiredMixin`); logout uza POST + CSRF.
- Formuláriu iha validasaun; upload foto limita ba JPG/PNG/WEBP no 3 MB.
- Formuláriu kontaktu iha honeypot anti-spam.
- Iha produsaun: `DEBUG=False`, cookie seguru, `SECRET_KEY` rasik.
- `/admin/` (Django Admin) iha Inglés no uza de'it atu hamutuk ho superuser; jestaun hotu halo iha `/painel/`.
