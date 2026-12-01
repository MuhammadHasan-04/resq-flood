# Frontend

The web app is the React prototype shown at the defense. It lives next to this repo, in
`../resqflood-prototype` (React 18, Vite, Tailwind, TypeScript), and its **Flood Detection** page now runs the
trained model through `resqflood/api/detect_api.py`.

Run everything with one command (see `docs/WEB_APP.md`):

```bash
bash scripts/start_web_app.sh        # inside WSL, then open http://localhost:8000
```

Still planned for FYP-2: a Leaflet map with roads coloured by state, route search and the crowd-report form.
A working static reference is `DADU_DATA/Dadu_Flood_Data_Atlas_offline.html`.
