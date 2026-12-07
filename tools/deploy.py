"""Despliega triggers/*.json y fuentes/*.json a fmw.param.* con MERGE. Solo corre desde GitHub Actions (environment dev).

Escribe solo lo que cambió (hash del JSON) y guarda la procedencia: commit, PR, autor, aprobador del PR y aprobador
del despliegue. El historial completo lo da Delta (DESCRIBE HISTORY). Valores siempre como parámetros, nunca concatenados.
"""
import hashlib, json, os, sys, time
from pathlib import Path

import requests
from databricks.sdk import WorkspaceClient
from databricks.sdk.service.sql import StatementParameterListItem as P

RAIZ = Path(__file__).resolve().parents[1]


def github(ruta):
    r = requests.get(f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}{ruta}", timeout=30,
                     headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Accept": "application/vnd.github+json"})
    r.raise_for_status()
    return r.json()


def procedencia():
    sha = os.environ.get("GITHUB_SHA", "local")
    if "GITHUB_TOKEN" not in os.environ:
        return {"commit_sha": sha, "pr": None, "autor_pr": None, "aprobador_pr": None, "aprobador_despliegue": None}
    prs = github(f"/commits/{sha}/pulls")
    pr = prs[0] if prs else None
    aprob = [r["user"]["login"] for r in github(f"/pulls/{pr['number']}/reviews") if r["state"] == "APPROVED"] if pr else []
    despl = [a["user"]["login"] for a in github(f"/actions/runs/{os.environ['GITHUB_RUN_ID']}/approvals")
             if a["state"] == "approved"]
    return {"commit_sha": sha, "pr": pr["number"] if pr else None, "autor_pr": pr["user"]["login"] if pr else None,
            "aprobador_pr": ",".join(dict.fromkeys(aprob)) or None, "aprobador_despliegue": ",".join(despl) or None}


def main():
    w = WorkspaceClient()
    wh = os.environ.get("DATABRICKS_WAREHOUSE_ID") or next(iter(w.warehouses.list())).id

    def sql(q, params):
        r = w.statement_execution.execute_statement(statement=q, warehouse_id=wh, wait_timeout="50s",
                                                    parameters=[P(name=k, value=None if v is None else str(v),
                                                                  type="INT" if k in ("pr", "dia") else None)
                                                                for k, v in params.items()])
        while r.status.state.value in ("PENDING", "RUNNING"):
            time.sleep(2)
            r = w.statement_execution.get_statement(r.statement_id)
        if r.status.state.value != "SUCCEEDED":
            sys.exit(f"Falló: {r.status.error.message}")
        return r.result.data_array if r.result else []

    prov = procedencia()
    cols_prov = "commit_sha = :commit_sha, pr = :pr, autor_pr = :autor_pr, aprobador_pr = :aprobador_pr, " \
                "aprobador_despliegue = :aprobador_despliegue, fecha_actualizacion = current_timestamp()"
    ins_prov = ":commit_sha, :pr, :autor_pr, :aprobador_pr, :aprobador_despliegue, current_timestamp()"
    cambios = 0
    for p in sorted((RAIZ / "triggers").glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        texto = json.dumps(d, ensure_ascii=False, sort_keys=True)
        h = hashlib.sha256(texto.encode()).hexdigest()
        if sql("SELECT 1 FROM fmw.param.trigger WHERE nombre = :n AND hash = :h", {"n": d["nombre"], "h": h}):
            continue
        sql(f"""MERGE INTO fmw.param.trigger t USING (SELECT :n AS nombre) s ON t.nombre = s.nombre
                WHEN MATCHED THEN UPDATE SET periodicidad = :per, hora = :hora, dia = :dia, activo = :act::boolean,
                  json = :json, hash = :h, {cols_prov}
                WHEN NOT MATCHED THEN INSERT (nombre, periodicidad, hora, dia, activo, json, hash, commit_sha, pr, autor_pr,
                  aprobador_pr, aprobador_despliegue, fecha_actualizacion)
                  VALUES (:n, :per, :hora, :dia, :act::boolean, :json, :h, {ins_prov})""",
            {"n": d["nombre"], "per": d["periodicidad"], "hora": d.get("hora"), "dia": d.get("dia"),
             "act": str(d["activo"]).lower(), "json": texto, "h": h, **prov})
        cambios += 1
        print("trigger desplegado:", d["nombre"])
    for p in sorted((RAIZ / "fuentes").glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        texto = json.dumps(d, ensure_ascii=False, sort_keys=True)
        h = hashlib.sha256(texto.encode()).hexdigest()
        if sql("SELECT 1 FROM fmw.param.fuente WHERE fuente_id = :f AND hash = :h", {"f": d["fuente_id"], "h": h}):
            continue
        sql(f"""MERGE INTO fmw.param.fuente t USING (SELECT :f AS fuente_id) s ON t.fuente_id = s.fuente_id
                WHEN MATCHED THEN UPDATE SET trigger = :tr, activo = :act::boolean, json = :json, hash = :h, {cols_prov}
                WHEN NOT MATCHED THEN INSERT (fuente_id, trigger, activo, json, hash, commit_sha, pr, autor_pr, aprobador_pr,
                  aprobador_despliegue, fecha_actualizacion)
                  VALUES (:f, :tr, :act::boolean, :json, :h, {ins_prov})""",
            {"f": d["fuente_id"], "tr": d["trigger"], "act": str(d["activo"]).lower(), "json": texto, "h": h, **prov})
        cambios += 1
        print("fuente desplegada:", d["fuente_id"])
    print(f"Despliegue terminado: {cambios} cambio(s); procedencia {prov}")


if __name__ == "__main__":
    main()
