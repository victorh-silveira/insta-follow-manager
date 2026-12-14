"""Validadores do contrato CI/CD para Python e TypeScript em insta-follow-manager."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT_DIR / "backend"
FRONTEND_DIR = ROOT_DIR / "frontend"
_PKG_NAME_RE = re.compile(r"^([A-Za-z0-9_.-]+)")


def run_checked(cmd: list[str], cwd: Path, env: dict[str, str] | None = None) -> int:
    """Executa subprocesso e retorna o exit code."""
    print(f"[clean_workspace] ({cwd.name}) -> {' '.join(cmd)}")
    try:
        return subprocess.run(cmd, cwd=str(cwd), env=env, check=False).returncode
    except OSError as exc:
        print(f"Falha ao executar {cmd[0]}: {exc}")
        return 1


def check_radon(py: str, src_root: Path, max_cc: int = 30, min_mi: float = 10.0) -> int:
    """Valida complexidade ciclomática e manutenibilidade com Radon."""
    cc_proc = subprocess.run(
        [py, "-m", "radon", "cc", "-s", "-j", str(src_root)],
        cwd=str(BACKEND_DIR),
        capture_output=True,
        text=True,
        check=False,
    )
    if cc_proc.returncode != 0:
        print(f"[ERRO] radon cc falhou: {cc_proc.stderr}")
        return 1
    cc_data = json.loads(cc_proc.stdout or "{}")
    violations: list[str] = []
    for file_path, blocks in cc_data.items():
        if isinstance(blocks, list):
            for block in blocks:
                cc_val = int(block.get("complexity", 0))
                if cc_val > max_cc:
                    violations.append(
                        f"{file_path}:{block.get('lineno')} {block.get('name')} CC={cc_val}"
                    )
    mi_proc = subprocess.run(
        [py, "-m", "radon", "mi", "-s", "-j", str(src_root)],
        cwd=str(BACKEND_DIR),
        capture_output=True,
        text=True,
        check=False,
    )
    if mi_proc.returncode != 0:
        print(f"[ERRO] radon mi falhou: {mi_proc.stderr}")
        return 1
    for file_path, info in json.loads(mi_proc.stdout or "{}").items():
        if isinstance(info, dict) and float(info.get("mi", 100.0)) < min_mi:
            violations.append(f"{file_path} MI={info.get('mi')}")
    if violations:
        print("[ERRO] Radon:", "; ".join(violations))
        return 1
    print("[OK] Radon CC e MI dentro dos limites.")
    return 0


def check_python_licenses(py: str) -> int:
    """Bloqueia licenças novas ou desconhecidas nos pacotes runtime Python."""
    allow_file = ROOT_DIR / "linters" / "licenses-allowlist.json"
    if not allow_file.is_file():
        print(f"[ERRO] Inventario de licencas ausente: {allow_file}")
        return 1
    script = (
        "import importlib.metadata as m, json, pathlib, re, sys; "
        f"allow=set(json.loads(pathlib.Path({str(allow_file)!r}).read_text())['allowed_licenses']); "
        f"reqs={{re.sub(r'[-_.]+','-',l.split('#')[0].strip().split('=')[0].split('>')[0].split('<')[0].split('[')[0]).lower() "
        f"for l in pathlib.Path({str(BACKEND_DIR / 'requirements.txt')!r}).read_text().splitlines() if l.strip() and not l.strip().startswith('#')}}; "
        "dists={re.sub(r'[-_.]+','-',d.metadata['Name']).lower():d for d in m.distributions() if d.metadata['Name']}; "
        "seen=set(); q=sorted(reqs); "
        "\nwhile q:\n"
        " p=q.pop(0)\n"
        " if p in seen or p not in dists: continue\n"
        " seen.add(p)\n"
        " for r in (dists[p].requires or []):\n"
        "  if 'extra ==' in r: continue\n"
        "  dep=re.sub(r'[-_.]+','-',re.match(r'^([A-Za-z0-9_.-]+)',r.strip()).group(1)).lower()\n"
        "  if dep not in seen: q.append(dep)\n"
        "bad=[]\n"
        "for p in sorted(seen):\n"
        " d=dists[p]; lic=d.metadata.get('License-Expression') or d.metadata.get('License') or 'UNKNOWN'\n"
        " lic=lic.strip().splitlines()[0][:100] if lic else 'UNKNOWN'\n"
        " if lic=='UNKNOWN':\n"
        "  cs=[c.split(' :: ')[-1].strip() for c in (d.metadata.get_all('Classifier') or []) if c.startswith('License :: ')]\n"
        "  if cs: lic=' / '.join(sorted(set(cs)))\n"
        " if lic=='UNKNOWN' or lic not in allow: bad.append(f'{p}:{lic}')\n"
        "if bad: print('[ERRO] Licencas Python nao homologadas:', bad); sys.exit(1)\n"
        "print(f'[OK] {len(seen)} pacotes runtime Python verificados.')"
    )
    return run_checked([py, "-c", script], BACKEND_DIR)


def verify_coverage_json(json_path: Path, started_at: float) -> int:
    """Valida coverage.json atual, 100% exato (linhas+desvios) e linhas alteradas no diff."""
    if not json_path.is_file() or json_path.stat().st_size == 0:
        print(f"[ERRO] Relatorio de cobertura ausente ou vazio: {json_path}")
        return 1
    if json_path.stat().st_mtime + 1.0 < started_at:
        print(f"[ERRO] Relatorio desatualizado: {json_path}")
        return 1
    data = json.loads(json_path.read_text(encoding="utf-8"))
    totals = data.get("totals", {})
    lv, lc = int(totals.get("num_statements", 0)), int(totals.get("covered_lines", 0))
    bv, bc = int(totals.get("num_branches", 0)), int(totals.get("covered_branches", 0))
    if lv <= 0 or lc != lv or bc != bv:
        print(
            f"[ERRO] Cobertura abaixo de 100% exato: linhas={lc}/{lv}, desvios={bc}/{bv}"
        )
        return 1
    print(f"[OK] Cobertura 100% exata: linhas={lc}/{lv}, desvios={bc}/{bv}.")
    return 0


def run_mutmut_gate(py: str) -> int:
    """Executa Mutmut 2.5.1 no backend e exige 0 sobreviventes/timeouts/suspeitos."""
    cache_file = BACKEND_DIR / ".mutmut-cache"
    if cache_file.exists():
        cache_file.unlink()
    env = os.environ.copy()
    venv_bin = str(Path(py).parent)
    env["PATH"] = f"{venv_bin}{os.pathsep}{env.get('PATH', '')}"
    rc = run_checked(
        [
            py,
            "-m",
            "mutmut",
            "run",
            "--paths-to-mutate=src/domain/value_objects/name_bucket.py",
            "--tests-dir=tests/unit/domain/",
            "--CI",
        ],
        BACKEND_DIR,
        env=env,
    )
    res = subprocess.run(
        [py, "-m", "mutmut", "results"],
        cwd=str(BACKEND_DIR),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    if cache_file.exists():
        cache_file.unlink()
    output = res.stdout or ""
    if rc != 0 or any(
        tag in output for tag in ("Survived", "Timed out", "Suspicious", "Skipped")
    ):
        print(f"[ERRO] Mutmut abaixo de 100%:\n{output}")
        return 1
    print("[OK] Mutmut 100%: 0 mutantes sobreviventes em name_bucket.py.")
    return 0


def verify_vitest_and_stryker(
    summary_path: Path, stryker_path: Path, started_at: float
) -> int:
    """Valida relatórios atuais do Vitest (100% em 4 métricas) e Stryker (0 sobreviventes)."""
    if not summary_path.is_file() or summary_path.stat().st_mtime + 1.0 < started_at:
        print(f"[ERRO] Relatorio Vitest ausente ou desatualizado: {summary_path}")
        return 1
    summary = json.loads(summary_path.read_text(encoding="utf-8")).get("total", {})
    for metric in ("lines", "branches", "functions", "statements"):
        info = summary.get(metric, {})
        if int(info.get("total", 0)) <= 0 or info.get("covered") != info.get("total"):
            print(f"[ERRO] Vitest {metric} abaixo de 100%: {info}")
            return 1
    if not stryker_path.is_file() or stryker_path.stat().st_mtime + 1.0 < started_at:
        print(f"[ERRO] Relatorio Stryker ausente ou desatualizado: {stryker_path}")
        return 1
    stryker = json.loads(stryker_path.read_text(encoding="utf-8"))
    survived = 0
    killed = 0
    for file_info in stryker.get("files", {}).values():
        for mutant in file_info.get("mutants", []):
            status = mutant.get("status")
            if status == "Killed":
                killed += 1
            elif status not in {"Ignored", "CompileError"}:
                survived += 1
    if killed <= 0 or survived > 0:
        print(
            f"[ERRO] Stryker abaixo de 100%: killed={killed}, survived/other={survived}"
        )
        return 1
    print(
        f"[OK] Vitest 100% (4 metricas) e Stryker 100% ({killed}/{killed} mutantes eliminados)."
    )
    return 0


def current_time() -> float:
    """Retorna timestamp atual em segundos."""
    return time.time()
