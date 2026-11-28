# Changelog

Todas las fechas usan el formato AAAA-MM-DD.

## [0.1.0] — 2026-11-27

Primera beta pública. La distribución soportada es el repositorio clonado
(GitHub-first); el paquete también puede instalarse desde el wheel/sdist.

### Añadido

- El paquete de importación pasa de `mesa` a `mesa_rol`, para no colisionar con
  el proyecto Mesa (agent-based modeling) de PyPI. Los comandos `mesa` y
  `mesa-mcp`, `bin/mesa` y `bin/mesa-mcp`, y el servidor MCP «mesa» no cambian.

- Licencia MIT para el código y avisos de atribución del SRD 5.2.1 y de la
  biblioteca CC0 en `LICENSE` y `NOTICE`.
- `CHANGELOG.md`, `SECURITY.md` y `MANIFEST.in`.
- CI en GitHub Actions para Python 3.10–3.14, lint y build de wheel/sdist.
- Workflow de release para tags `v*` con artefactos y notas generadas.
- `mesa --version` y el console script `mesa-mcp` (el servidor MCP también queda
  disponible al instalar el paquete).

### Corregido

- `mesa pausar --commit` ahora fuerza los archivos narrativos de partidas
  nuevas (ignoradas por `.gitignore`) sin commitear candados, transacciones,
  sesiones del narrador ni imágenes raster locales.
- `mesa servir` ya no arranca Hermes por defecto ni activa Tailscale sin
  `--tailscale`; sin `--agente` abre el visor sin chat.
- `mesa retomar`, `mesa nueva` y `mesa guardar` muestran rutas absolutas, para
  que el narrador las encuentre también con el paquete instalado.
- `mesa harness verificar` distingue entre checkout y wheel instalado.
- Evento `mundo trazo`: el tipo de trazo ya no pisa el tipo de evento.
- README actualizado: clonado, requisitos, quickstart, estado 2024, seguridad y
  licencias.

### Pendiente para 1.0

- Publicar el paquete en PyPI (`mesa-de-rol` en el índice, importable como
  `mesa_rol`) cuando el equipo lo decida; el nombre de distribución ya no
  colisiona.
- Tests de navegador del visor y más cobertura de la interfaz.
