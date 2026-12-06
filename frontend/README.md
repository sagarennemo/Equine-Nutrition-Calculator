# EquiNutr web interface

The Vue frontend for EquiNutr. It uses the FastAPI backend in `../src/api.py` for reading hay analyses and calculating rations.

## Run it

Start the API first (from `../src`: `fastapi dev api.py`), then:

```bash
npm install   # first time only
npm run dev   # http://localhost:5173
```

The API address defaults to `http://127.0.0.1:8000`. To change it, create `.env` in this folder:

```
VITE_API_URL=http://127.0.0.1:8000
```

`npm run build` writes a production build to `dist/`.

## Structure

- `src/api/client.js`: every request to the API, and turning its errors into readable messages
- `src/state.js`: the state shared by all steps (hay values, horse, result)
- `src/nutrients.js`: nutrient and feed names, units, number formatting
- `src/components/`: one component per view, plus the coverage bar
- `src/styles/base.css`: colours, fonts, buttons and form fields
