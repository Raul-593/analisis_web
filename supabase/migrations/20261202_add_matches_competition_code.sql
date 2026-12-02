-- Hasta esta migración, el sincronizador solo ha importado Champions League.
-- El valor por defecto también permite que siga funcionando durante el despliegue.
alter table public.matches
    add column competition_code text not null default 'CL';
