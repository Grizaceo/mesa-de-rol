"""Sesiones: el traspaso entre narradores, sea cual sea su harness.

Todo vive en partida.json, no en la memoria del harness:
  sesion  quién narra ahora (harness/modelo) y desde cuándo; se cierra al pausar
  pausa   qué quedó pendiente al parar; se borra al registrar el siguiente turno
"""

from __future__ import annotations

import os
import subprocess

from . import estado, informes


def retomar(slug: str, narrador: str | None = None) -> str:
    datos = estado.cargar(slug)
    anterior = (datos.get("sesion") or {}).get("narrador") or (datos.get("pausa") or {}).get("narrador")
    # Nunca se hereda el narrador anterior: la bitácora compara narradores y no debe mentir.
    actual = narrador or os.environ.get("MESA_NARRADOR") or "sin identificar"
    datos["sesion"] = {"narrador": actual, "desde": estado.ahora()}
    estado.escribir(slug, datos=datos, eventos=[{"tipo": "sesion_retomada", "narrador": actual, "narrador_anterior": anterior}])

    lineas = [f"# Retomar — {datos.get('titulo')} ({slug})", ""]
    lineas.append(f"Narra ahora: **{actual}**" + (f" (antes: {anterior})" if anterior and anterior != actual else ""))
    if actual == "sin identificar":
        lineas.append('⚠ Identifícate: `bin/mesa retomar --narrador "<harness>/<modelo>"` (o $MESA_NARRADOR).')
    anteriormente = informes.anteriormente(slug)
    lineas += ([""] + [anteriormente] if anteriormente else []) + ["", informes.contexto(slug)]
    return "\n".join(lineas)


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(estado.RAIZ), *args], capture_output=True, text=True)


def _archivos_de_partida(slug: str) -> list[str]:
    """Archivos narrativos de una partida, sin estado de ejecución ni imágenes locales.

    `partidas/*` está en `.gitignore` para que las partidas se queden en cada equipo.
    `pausar --commit` es la excepción deliberada: guarda solo lo que hace falta para
    retomar en otra máquina, no candados, transacciones, sesiones del narrador ni
    imágenes raster pesadas.
    """
    base = estado.RAIZ / "partidas" / slug
    if not base.is_dir():
        return []
    excluidos = {".candado", ".narrador.json", "eventos.jsonl.tmp"}
    raster = {".png", ".jpg", ".jpeg", ".webp"}
    archivos = []
    for ruta in sorted(base.rglob("*")):
        if not ruta.is_file():
            continue
        if ruta.name in excluidos or ruta.name.startswith(".transaccion.json"):
            continue
        if ruta.suffix.lower() in raster:
            continue
        archivos.append(str(ruta.relative_to(estado.RAIZ)))
    return archivos


def pausar(slug: str, pendiente: str, commit: bool = False) -> str:
    datos = estado.cargar(slug)
    avisos = informes.revisar(datos)
    narrador = estado.narrador_actual(slug)
    datos["pausa"] = {"pendiente": pendiente, "cuando": estado.ahora(), "narrador": narrador}
    datos.pop("sesion", None)  # la sesión termina aquí; el próximo narrador se identifica al retomar
    evento = {"tipo": "sesion_pausada", "pendiente": pendiente, **({"narrador": narrador} if narrador else {})}
    estado.escribir(slug, datos=datos, eventos=[evento])
    salida = [f"⚠ {a}" for a in avisos]
    salida.append("Partida en pausa. Al retomar, en cualquier harness: `bin/mesa retomar --narrador \"<harness>/<modelo>\"`.")
    if commit:
        salida.append(_commit(slug, pendiente, narrador))
    return "\n".join(salida)


def _commit(slug: str, pendiente: str, narrador: str | None) -> str:
    if _git("rev-parse", "--is-inside-work-tree").returncode != 0:
        return "No es un repo git: nada que commitear."

    # `lecciones/` y `biblioteca/` se añaden normal; la partida va forzada porque
    # `.gitignore` ignora `partidas/*` a propósito, pero `--commit` es la excepción.
    rutas: list[str] = []
    for carpeta in ("lecciones", "biblioteca"):
        if (estado.RAIZ / carpeta).exists():
            r = _git("add", "--", carpeta)
            if r.returncode != 0:
                return f"git add {carpeta} falló: {r.stderr.strip() or r.stdout.strip()}"
            rutas.append(carpeta)

    archivos = _archivos_de_partida(slug)
    if archivos:
        r = _git("add", "-f", "--", *archivos)
        if r.returncode != 0:
            return f"git add partidas/{slug} falló: {r.stderr.strip() or r.stdout.strip()}"
        rutas.extend(archivos)

    if not rutas or _git("diff", "--cached", "--quiet", "--", *rutas).returncode == 0:
        return "Sin cambios que commitear."
    resumen = pendiente if len(pendiente) <= 60 else pendiente[:57] + "..."
    mensaje = f"pausa({slug}): {resumen}\n\nNarrador: {narrador or 'sin identificar'}"
    r = _git("commit", "-m", mensaje, "--", *rutas)
    if r.returncode != 0:
        return f"git commit falló: {r.stderr.strip() or r.stdout.strip()}"
    hash_ = _git("rev-parse", "--short", "HEAD").stdout.strip()
    return f"Commit {hash_}. Para seguir en un harness remoto (Devin, Codex cloud...), haz `git push`."
