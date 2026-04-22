# Static Assets Directory

Place any static files here (CSS, JS, images) for the Flask dashboard.

The main dashboard is served entirely from `dashboard/app.py` using
inline HTML with CDN-hosted Leaflet.js — no static files are required
for basic operation.

## Optional Enhancements
To add a custom logo or favicon:
- Place `favicon.ico` here
- Place `logo.png` here
- Reference in `app.py`: `url_for('static', filename='logo.png')`
