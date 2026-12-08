# website

Static site for this study, built with Vite.

- `npm ci`, then `npm run build` (runs build/project_data.py, which writes public/data.json from the validated results, then builds dist/).
- `npm run check`: build/check_projection.py compares every field of dist/data.json back to claims.json and results/.
- `npm run preview`: serves dist/ on 127.0.0.1.
- tools/check_export.py `<export.json>`: checks an exported comparison against data.json.
- `SITE_BASE` sets the base path (default `./`).
- UI-SPEC.md records the design decisions; UNSLOP_REVIEW.md records the design review.
