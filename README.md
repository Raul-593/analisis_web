# Champions League: clasificación y eliminatorias

Aplicación en Python y [Reflex](https://reflex.dev) para consultar la temporada más reciente guardada en Supabase. La fase de liga muestra la clasificación calculada a partir de partidos finalizados con marcador completo. En las eliminatorias se pueden consultar los equipos, la fecha y hora (UTC), el marcador y el estado de cada partido.

## Preparar el entorno

Desde la raíz del repositorio, entra en `champions_web/` y crea un entorno virtual. Los workflows de GitHub Actions usan Python 3.12.

**Windows (PowerShell):**

```powershell
cd champions_web
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux o macOS:**

```bash
cd champions_web
python3.12 -m venv .venv
source .venv/bin/activate
```

Con el entorno activo, instala las dependencias:

```bash
python -m pip install -r requirements.txt
```

## Ejecutar el proyecto

Ejecuta estos comandos desde `champions_web/`. Puedes definir las variables en el entorno o en `champions_web/.env`, que Git ignora.

| Operación | Comando | Variables necesarias |
| --- | --- | --- |
| Arrancar la web en desarrollo | `python -m reflex run` | `SUPABASE_URL` y `SUPABASE_KEY`, con permiso de lectura en `matches` |
| Ejecutar las pruebas | `python -m unittest discover -s tests -v` | Ninguna; las pruebas usan datos en memoria y simulan los servicios externos |
| Sincronizar los partidos | `python -m data_pipeline.sync_matches` | `FOOTBALL_DATA_API_KEY`, `SUPABASE_URL` y `SUPABASE_KEY`, con permiso de inserción y actualización en `matches` |

Para ver la web, abre la URL que imprime Reflex en la terminal. La web lee la tabla `matches` de Supabase; arrancarla no descarga partidos. Para actualizar los datos, ejecuta la sincronización: descarga los partidos de Football-Data y los inserta o actualiza en esa tabla. Si un partido programado aún no tiene ambos equipos, registra su ID y vuelve a evaluarlo en la siguiente ejecución.

## GitHub Actions

- [Pruebas](.github/workflows/tests.yml): ejecuta la suite en cada `push` y `pull_request`, sin credenciales de Football-Data ni de Supabase.
- [Sincronización](.github/workflows/sync_matches.yml): actualiza Champions (`CL`) y Premier League (`PL`) según su calendario o desde **Actions → Sync Champions League and Premier League Matches → Run workflow**. Usa los secretos configurados para la sincronización. Antes de desplegar esta versión, aplica la [migración de competición](supabase/migrations/20261202_add_matches_competition_code.sql). La web sigue mostrando la última temporada de Champions.
