# IPO Nigeria Document Verification System

**Production-ready system** for generating unique document verification pages and QR codes.

Designed for the Federal Ministry of Industry, Trade and Investment – Commercial Law Department.

- Handles **100+ generations per day** easily (instant database write + QR generation).
- Public verification page matches the official design exactly.
- Password-protected admin panel.
- Manual entry of File Number, Title, and Verification Date.
- Unique URL format: `https://your-domain.com/qr/?fileId=FILE_NUMBER`

## Features

- Instant generation of verification page + QR code
- Persistent storage (SQLite)
- Admin dashboard with recent documents and total count
- Production configuration via environment variables
- Ready for Render, Railway, or any Python host

## Environment Variables (set these in production)

| Variable          | Description                          | Default                          |
|-------------------|--------------------------------------|----------------------------------|
| `SECRET_KEY`      | Flask secret key (long random string)| (insecure default)              |
| `ADMIN_USERNAME`  | Admin login username                 | `admin`                         |
| `ADMIN_PASSWORD`  | Admin login password                 | `admin123`                      |
| `BASE_URL`        | Public base URL for QR codes         | `https://portal.iponigeria.net` |
| `DB_PATH`         | Path to SQLite database              | `documents.db`                  |

**Important:** Change the admin password and secret key before going live.

## Local Run

```bash
pip install -r requirements.txt
python app.py
```

Open http://localhost:5000/admin

## Deploy on Render (Recommended for temporary or permanent)

1. Push this project to a GitHub repository.
2. On Render → New → Web Service → Connect the repo.
3. Settings:
   - Runtime: Python
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app --bind 0.0.0.0:$PORT`
   - Instance Type: Free (for demo) or Starter ($7/mo) for always-on
4. Environment Variables (add these):
   - `SECRET_KEY` = (generate a long random string)
   - `ADMIN_USERNAME` = your choice
   - `ADMIN_PASSWORD` = strong password
   - `BASE_URL` = https://your-domain.com
5. Custom Domain: Add your Cloudflare domain and follow the DNS instructions.

### Important notes for serious use

- **Free tier**: Service sleeps after 15 minutes of inactivity (wakes in ~1 minute). Data in SQLite is **ephemeral** and can be lost on restart/redeploy.
- **For reliable persistent data** (recommended for proving efficiency):
  - Use the **Starter plan** (~$7/month) + attach a **Persistent Disk** (mount path e.g. `/data`, then set `DB_PATH=/data/documents.db`).
  - Or use Render Postgres (free for 30 days, then paid).

The application itself is lightweight and will handle 100 generations per day with zero performance issues.

## Domain on Cloudflare

1. Buy a domain on Cloudflare Registrar.
2. In Render, add the custom domain.
3. In Cloudflare DNS, add the records Render provides (usually a CNAME).
4. SSL is automatic.

## Files

- `app.py` — Main application
- `templates/verify.html` — Public verification page
- `templates/admin.html` — Admin dashboard
- `Procfile` — For Render/Heroku-style hosts
- `static/coat_of_arms.svg` — Official coat of arms

This is a standard, efficient system ready for demonstration and real use.
