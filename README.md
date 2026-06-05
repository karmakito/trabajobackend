# AquaCheck — Monitoreo Hídrico Nacional

Plataforma ciudadana para registrar y visualizar la calidad del agua en Chile (ODS 6).
Permite cargar reportes con mediciones (pH, metales pesados, turbidez, etc.), genera
alertas automáticas cuando un parámetro supera la norma chilena NCh 409 / OMS, y los
muestra en un mapa nacional con clima reciente de cada punto (Open-Meteo).

Construido con **Django 4.2** + **MySQL**.

## Requisitos

- Python 3.11+
- MySQL 8 (o MariaDB) corriendo en local
- Una base de datos creada (por defecto `aquacheck`)

## Instalación local

```bash
# 1. Clonar
git clone https://github.com/karmakito/trabajobackend.git
cd trabajobackend

# 2. Entorno virtual
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux / macOS

# 3. Dependencias
pip install -r requirements.txt

# 4. Variables de entorno
copy .env.example .env        # Windows  (cp en Linux/macOS)
# Edita .env y completa SECRET_KEY y los datos de tu MySQL
```

Crea la base de datos en MySQL antes de migrar:

```sql
CREATE DATABASE aquacheck CHARACTER SET utf8mb4;
```

```bash
# 5. Migraciones y datos iniciales
python manage.py migrate
python manage.py seed_inicial        # roles, parámetros, fuentes y ubicaciones de Chile

# 6. (opcional) Usuario administrador para el panel /admin
python manage.py createsuperuser

# 7. Correr
python manage.py runserver
```

La app queda en http://127.0.0.1:8000 y el panel de administración en http://127.0.0.1:8000/admin

## Variables de entorno

Todas se configuran en `.env` (ver `.env.example`):

| Variable | Descripción | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Clave secreta de Django. **Genera una propia en producción.** | clave de desarrollo |
| `DEBUG` | `True` en desarrollo, `False` en producción | `True` |
| `ALLOWED_HOSTS` | Hosts permitidos, separados por coma | `127.0.0.1,localhost` |
| `DB_NAME` / `DB_USER` / `DB_PASSWORD` / `DB_HOST` / `DB_PORT` | Conexión MySQL | `aquacheck` / `root` / vacío / `127.0.0.1` / `3306` |

Para generar una `SECRET_KEY` nueva:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

## Estructura

```
configuracion/   Configuración del proyecto Django (settings, urls, wsgi)
monitoreo/       App principal: modelos, vistas, formularios, plantillas
  management/    Comandos: seed_inicial, migrar_sqlite
  templates/     Plantillas HTML (Bootstrap 5 + Leaflet)
```

## Despliegue a producción

Antes de desplegar, en el `.env` del servidor:

- `DEBUG=False`
- `SECRET_KEY` única y secreta (no la de desarrollo)
- `ALLOWED_HOSTS` con tu dominio real

## Contacto

Proyecto académico — AquaCheck.
