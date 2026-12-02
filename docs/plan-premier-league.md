# Plan: sincronizar la Premier League junto a la Champions

El comando `python -m data_pipeline.sync_matches` mantendrá la descarga de Champions (`CL`) y añadirá una segunda petición para Premier League (`PL`). Ambas competiciones compartirán `public.matches`; cada partido conservará el ID de Football-Data y llevará su `competition_code`.

## Orden de implementación

1. **Preparar Supabase.** Aplicar [la migración de `matches`](../supabase/migrations/20261202_add_matches_competition_code.sql) antes de desplegar el código. `competition_code` será obligatorio. El valor por defecto `CL` identifica el histórico y permite que la sincronización actual siga escribiendo durante el despliegue.
2. **Aislar la vista de Champions.** En `champions_web/cl_stats/services/stage_matches.py`, filtrar por `competition_code = 'CL'` al buscar la última temporada, calcular la clasificación y consultar los partidos por fase. Hacerlo antes de cargar la Premier: una temporada de Premier más reciente podría dejar vacía la vista de Champions.
3. **Añadir la petición.** En `football_data_client.py`, parametrizar el código de la competición y reutilizar la autenticación `X-Auth-Token`, el timeout y la validación de respuesta. La sincronización hará un `GET /v4/competitions/CL/matches` y un `GET /v4/competitions/PL/matches` contra `api.football-data.org`, sin cambiar la selección actual de temporada del proveedor.
4. **Guardar cada lote con su código.** Añadir `competition_code` a `Match` y pasar el código solicitado a `transform_to_match`. Si el partido trae `competition.code`, comprobar que coincide. En `sync_matches.py`, validar y guardar cada lote con el `upsert` existente por ID. Mantener el tratamiento de equipos pendientes y registrar los totales por competición. Si falla la segunda petición, la ejecución debe indicar el fallo; repetirla actualizará los partidos ya guardados sin duplicarlos.
5. **Activar la sincronización.** El workflow `.github/workflows/sync_matches.yml` ya invoca el comando. Ajustar su calendario para cubrir también las jornadas de fin de semana de Premier y conservar las ejecuciones de Champions. Hacer la primera carga desde `workflow_dispatch` tras desplegar los filtros de lectura.

## Cómo comprobarlo

- Con respuestas simuladas, verificar las dos URL, los códigos enviados al `upsert` y que un error HTTP de Premier no se interprete como una lista vacía.
- Probar la vista con partidos de ambas competiciones en la misma temporada y con una temporada posterior solo de Premier: debe seguir mostrando la última Champions disponible.
- Antes de la primera carga, esta consulta debe devolver solo `CL` si hay histórico. Después de la carga debe aparecer también `PL`. Repetir con la misma respuesta del proveedor debe mantener los recuentos:

  ```sql
  select competition_code, season, count(*) as partidos
  from public.matches
  group by competition_code, season
  order by competition_code, season;
  ```
