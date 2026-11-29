# Despliegue en Streamlit Community Cloud

La demo (`app/app.py`) está lista para Streamlit Community Cloud:

- `requirements.txt` solo trae dependencias de ejecución (la app importa `src/` por ruta, sin instalar el paquete).
- **Datos:** el repositorio no incluye el corpus. Al arrancar, la app descarga la edición Medium
  desde `github.com/open-quipu/quipus` (~8 MB, unos segundos) y compara su SHA-256 con el de
  `results/*/meta.json`. Si Open Quipu actualizara la base, la barra lateral lo avisa.
- **Resultados precalculados** en `results/huanuco_canonico/`. La corrida completa tarda unos
  9 minutos y no se hace en la nube: la app solo recalcula alineamientos individuales,
  los pesos en vivo y los nulos a pedido.
- Tema y configuración: `.streamlit/config.toml`.

## Pasos (una sola vez, ~5 minutos)

1. Entrar a <https://share.streamlit.io> con la cuenta de GitHub **Seb0401**.
2. **Create app → Deploy a public app from GitHub**.
3. Completar:
   - Repository: `Seb0401/huaranga`
   - Branch: `main` (después de fusionar el PR; para probar antes, usar `p2/motor`)
   - Main file path: `app/app.py`
   - App URL: por ejemplo `huaranga` → `https://huaranga.streamlit.app`
4. **Advanced settings → Python version: 3.12**.
5. **Deploy.** El primer arranque instala dependencias y descarga la base (1-2 min).

## Repo privado

Mientras el repo sea privado, Streamlit pedirá permiso para acceder a repos privados de GitHub
y la app quedará **privada** (solo invitados). Para el jurado hay dos opciones:
- Hacer público el repo (obligatorio de todas formas antes del domingo 09:15) y redeplegar, o
- En la app: **Settings → Sharing → "This app is public"**.

## Actualizar resultados

```bash
python -m huaranga.motor.run && python -m huaranga.motor.validate
git add results && git commit -m "Actualizar resultados" && git push
```
Streamlit Cloud redepliega solo con cada push a la rama configurada.

## Plan B para el pitch

Si la nube falla durante el pitch: `streamlit run app/app.py` en local, con la base en `data/`.
Los equipos remotos además entregan un video de la demo (bases §11).
