# Seguridad

## Cómo reportar

No abras un issue público con detalles explotables. Usa **Security → Report a
vulnerability** en el repositorio de GitHub; si no está disponible, escribe al
mantenedor que figura en `pyproject.toml`.

Incluye versión, sistema operativo, comando exacto, y si el visor se abrió con
`--host`, `--tailscale` o `--sala`.

## Superficie y valores por defecto

- `mesa servir` escucha en `127.0.0.1:8765` por defecto.
- Sin `--agente`, el visor no tiene chat y no lanza ningún proceso de IA.
- `--tailscale` y `--sala` son **opt-in**. Sin ellos no se acepta escritura
  remota.
- `--host 0.0.0.0` permite leer desde la red local, pero no escribir: la
  escritura del visor exige loopback y `Host` local, o la autenticación de
  Tailscale/sala.
- El chat con un agente ACP le da acceso al equipo según sus permisos. Revisa
  cada permiso en el chat; las herramientas de la mesa y la lectura pasan solas,
  pero editar archivos fuera de la partida, ejecutar comandos o salir a la red
  se piden aparte.
- `director.md` no lo sirve el visor ni lo imprime la CLI. No lo pegues en el
  chat ni lo commitees si contiene secretos de una partida privada.

El detalle de la política CLI/MCP/visor está en `guias/seguridad.md`.
