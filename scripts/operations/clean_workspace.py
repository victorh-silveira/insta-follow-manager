"""Verificações compartilhadas pelo pre-commit, Makefile e CI."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from quality_checks import (
    check_python_licenses,
    check_radon,
    current_time,
    run_mutmut_gate,
    verify_coverage_json,
    verify_vitest_and_stryker,
)

ROOT_DIR = Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT_DIR / "backend"
FRONTEND_DIR = ROOT_DIR / "frontend"

IGNORED_DIRS = {
    ".git",
    ".venv",
    ".venv-wsl",
    "node_modules",
    ".next",
    "__pycache__",
    ".pytest_cache",
}
_SENSITIVE_KEY_RE = re.compile(
    r"(password|secret|token|api_key|private_key)\s*[:=]\s*['\"][^'\"]+['\"]", re.I
)


def resolve_backend_python() -> str:
    """Seleciona o interpretador do ambiente virtual do backend para o sistema atual."""
    if python := os.environ.get("INSTA_GATE_PYTHON"):
        return str(Path(shutil.which(python) or python).absolute())
    if sys.platform == "win32":
        candidates = [BACKEND_DIR / ".venv" / "Scripts" / "python.exe"]
    else:
        candidates = [
            BACKEND_DIR / ".venv-wsl" / "bin" / "python",
            BACKEND_DIR / ".venv" / "bin" / "python",
        ]
    for candidate in candidates:
        if candidate.exists():
            return str(candidate)
    return sys.executable


def run_cmd(cmd: list[str], cwd: Path) -> int:
    """Executa um processo com saída direta no terminal."""
    print(f"[clean_workspace] ({cwd.name}) -> {' '.join(cmd)}")
    try:
        return subprocess.run(cmd, cwd=str(cwd), check=False).returncode
    except OSError as exc:
        print(f"Falha ao executar {cmd[0]}: {exc}")
        return 1


def iter_project_files(*extensions: str) -> list[Path]:
    """Lista os arquivos do projeto pelas extensões solicitadas."""
    matched: list[Path] = []
    for root, dirs, files in os.walk(ROOT_DIR):
        dirs[:] = [name for name in dirs if name not in IGNORED_DIRS]
        for name in files:
            path = Path(root) / name
            if path.suffix.lower() in extensions:
                matched.append(path)
    return sorted(matched)


def _node_bin(name: str) -> str:
    return f"{name}.cmd" if sys.platform == "win32" else name


def run_python(stage: str, coverage_fail_under: int) -> int:
    py = resolve_backend_python()
    if stage == "lint":
        rc = run_cmd([py, "-m", "ruff", "check", "src", "tests"], BACKEND_DIR)
        rc = rc or run_cmd(
            [py, "-m", "ruff", "format", "--check", "src", "tests"], BACKEND_DIR
        )
        rc = rc or run_cmd(
            [py, "-m", "interrogate", "-c", "pyproject.toml", "src"], BACKEND_DIR
        )
        rc = rc or check_radon(py, BACKEND_DIR / "src")
        return rc or run_cmd([py, "-m", "vulture"], BACKEND_DIR)

    if stage == "validate":
        rc = run_cmd([py, "-m", "mypy", "--config-file", "pyproject.toml"], BACKEND_DIR)
        return rc or run_cmd(
            [py, "-m", "compileall", "-q", "src", "tests"], BACKEND_DIR
        )

    if stage == "security":
        cmd = [
            "gitleaks",
            "detect",
            "--redact",
            "--source",
            ".",
            "--config",
            ".gitleaks.toml",
        ]
        if not (ROOT_DIR / ".git").exists():
            cmd.append("--no-git")
        rc = run_cmd(cmd, ROOT_DIR)
        rc = rc or run_cmd([py, "-m", "bandit", "-r", "src", "-ll"], BACKEND_DIR)
        rc = rc or run_cmd(
            [py, "-m", "pip_audit", "--ignore-vuln", "CVE-2026-137940"],
            BACKEND_DIR,
        )
        return rc or check_python_licenses(py)

    if stage == "test":
        cov_json = BACKEND_DIR / "build" / "coverage.json"
        if cov_json.exists():
            cov_json.unlink()
        started_at = current_time()
        cmd = [
            py,
            "-m",
            "pytest",
            "--cov=src",
            "--cov-branch",
            "--cov-report=term-missing",
            f"--cov-report=json:{cov_json}",
            f"--cov-fail-under={coverage_fail_under}",
        ]
        rc = run_cmd(cmd, BACKEND_DIR)
        rc = rc or verify_coverage_json(cov_json, started_at)
        return rc or run_mutmut_gate(py)

    if stage == "build":
        rc = run_cmd(
            [py, "-c", "from src.presentation.main import app; assert app is not None"],
            BACKEND_DIR,
        )
        return rc or run_cmd(
            [py, "-m", "build", "--wheel", "--no-isolation", "--outdir", "dist"],
            BACKEND_DIR,
        )

    if stage == "clean":
        for folder in (
            ".pytest_cache",
            ".ruff_cache",
            ".mypy_cache",
            "htmlcov",
            "build",
            "dist",
            "mutants",
        ):
            target = BACKEND_DIR / folder
            if target.exists():
                shutil.rmtree(target, ignore_errors=True)
        for root_folder in ("build", "dist"):
            target = ROOT_DIR / root_folder
            if target.exists():
                shutil.rmtree(target, ignore_errors=True)
        for cov_file in (
            ROOT_DIR / ".coverage",
            BACKEND_DIR / ".coverage",
            BACKEND_DIR / ".mutmut-cache",
        ):
            if cov_file.exists():
                cov_file.unlink(missing_ok=True)
        return 0

    raise ValueError(f"Unsupported stage for python: {stage}")


def run_typescript(stage: str) -> int:
    npx = _node_bin("npx")
    if stage == "lint":
        return run_cmd([npx, "eslint", "src/types", "src/services"], FRONTEND_DIR)
    if stage == "validate":
        rc = run_cmd([npx, "next", "typegen"], FRONTEND_DIR)
        return rc or run_cmd([npx, "tsc", "--noEmit"], FRONTEND_DIR)
    if stage == "security":
        tsconfig = json.loads(
            (FRONTEND_DIR / "tsconfig.json").read_text(encoding="utf-8")
        )
        if not tsconfig.get("compilerOptions", {}).get("strict"):
            print(
                "[clean_workspace] TypeScript strict mode deve estar habilitado em tsconfig.json."
            )
            return 1
        return 0
    if stage == "test":
        npm = _node_bin("npm")
        started_at = current_time()
        rc = run_cmd([npx, "tsc", "--noEmit", "--noUnusedLocals"], FRONTEND_DIR)
        rc = rc or run_cmd([npm, "run", "test:coverage"], FRONTEND_DIR)
        rc = rc or run_cmd([npm, "run", "test:mutation"], FRONTEND_DIR)
        summary_path = FRONTEND_DIR / "coverage" / "coverage-summary.json"
        stryker_path = FRONTEND_DIR / "reports" / "mutation" / "mutation.json"
        return rc or verify_vitest_and_stryker(summary_path, stryker_path, started_at)
    if stage == "build":
        rc = run_cmd([npx, "next", "typegen"], FRONTEND_DIR)
        return rc or run_cmd(
            [npx, "tsc", "--noEmit", "--incremental", "false"], FRONTEND_DIR
        )
    return 0


def run_react(stage: str) -> int:
    npx = _node_bin("npx")
    components = sorted((FRONTEND_DIR / "src" / "components").glob("*.tsx"))
    if stage == "lint":
        return run_cmd([npx, "eslint", "src/components", "src/app"], FRONTEND_DIR)
    if stage == "validate":
        for comp in components:
            if '"use client"' not in comp.read_text(encoding="utf-8"):
                print(
                    f"[clean_workspace] Diretiva 'use client' ausente em {comp.name}."
                )
                return 1
        return 0
    if stage == "security":
        for comp in components:
            if "dangerouslySetInnerHTML" in comp.read_text(encoding="utf-8"):
                print(
                    f"[clean_workspace] Uso inseguro de dangerouslySetInnerHTML em {comp.name}."
                )
                return 1
        return 0
    if stage == "test":
        for comp in components:
            text = comp.read_text(encoding="utf-8")
            if "export function " not in text:
                print(f"[clean_workspace] Componente sem export nomeado: {comp.name}")
                return 1
        return 0
    if stage == "build":
        return run_cmd([npx, "tsc", "--noEmit"], FRONTEND_DIR)
    return 0


def run_nextjs(stage: str) -> int:
    npm = _node_bin("npm")
    npx = _node_bin("npx")
    if stage == "lint":
        return run_cmd([npm, "run", "lint"], FRONTEND_DIR)
    if stage == "validate":
        next_cfg = (FRONTEND_DIR / "next.config.ts").read_text(encoding="utf-8")
        if 'output: "standalone"' not in next_cfg:
            print("[clean_workspace] next.config.ts deve conter output: 'standalone'.")
            return 1
        return 0
    if stage == "security":
        return run_cmd([npm, "audit", "--omit=dev", "--audit-level=high"], FRONTEND_DIR)
    if stage == "test":
        return run_cmd([npx, "next", "typegen"], FRONTEND_DIR)
    if stage == "build":
        return run_cmd([npm, "run", "build"], FRONTEND_DIR)
    if stage == "clean":
        next_dir = FRONTEND_DIR / ".next"
        if next_dir.exists():
            shutil.rmtree(next_dir, ignore_errors=True)
        return 0
    return 0


def run_tailwind(stage: str) -> int:
    globals_css = FRONTEND_DIR / "src" / "app" / "globals.css"
    next_config = FRONTEND_DIR / "next.config.ts"
    if stage == "lint":
        if not globals_css.exists():
            return 1
        if '@import "tailwindcss"' not in globals_css.read_text(encoding="utf-8"):
            print("[clean_workspace] @import 'tailwindcss' ausente em globals.css.")
            return 1
        return 0
    if stage == "validate":
        if "@tailwindcss/turbopack" not in next_config.read_text(encoding="utf-8"):
            print(
                "[clean_workspace] Loader @tailwindcss/turbopack ausente em next.config.ts."
            )
            return 1
        return 0
    if stage == "security":
        if "http://" in globals_css.read_text(encoding="utf-8"):
            print("[clean_workspace] URL HTTP insegura detectada em globals.css.")
            return 1
        return 0
    if stage == "test":
        tsx_files = list((FRONTEND_DIR / "src").rglob("*.tsx"))
        if not any("className=" in f.read_text(encoding="utf-8") for f in tsx_files):
            print(
                "[clean_workspace] Nenhuma classe utilitaria Tailwind encontrada em src/*.tsx."
            )
            return 1
        return 0
    if stage == "build":
        css_dir = FRONTEND_DIR / ".next" / "static"
        if not css_dir.exists():
            return run_cmd([_node_bin("npm"), "run", "build"], FRONTEND_DIR)
        return 0
    return 0


def run_docker(stage: str) -> int:
    infra_docker = ROOT_DIR / "infra" / "docker"
    compose_file = infra_docker / "docker-compose.yml"
    dockerfiles = [
        infra_docker / "backend.Dockerfile",
        infra_docker / "frontend.Dockerfile",
    ]
    if stage == "lint":
        for df in dockerfiles:
            rc = run_cmd(["hadolint", str(df)], ROOT_DIR)
            if rc:
                return rc
        return 0
    if stage == "validate":
        return run_cmd(
            ["docker", "compose", "-f", str(compose_file), "config", "--quiet"],
            ROOT_DIR,
        )
    if stage == "security":
        return run_cmd(
            [
                "trivy",
                "config",
                "--exit-code",
                "1",
                "--severity",
                "HIGH,CRITICAL",
                "infra",
            ],
            ROOT_DIR,
        )
    if stage == "test":
        for df in dockerfiles:
            content = df.read_text(encoding="utf-8")
            if (
                "tini" not in content
                or "USER " not in content
                or "HEALTHCHECK " not in content
            ):
                print(f"[clean_workspace] Requisitos seniores ausentes em {df}.")
                return 1
        return 0
    if stage == "build":
        return run_cmd(
            ["docker", "compose", "-f", str(compose_file), "build"], ROOT_DIR
        )
    return 0


def run_shell(stage: str) -> int:
    scripts = iter_project_files(".sh")
    rel_scripts = [s.relative_to(ROOT_DIR).as_posix() for s in scripts]
    if not rel_scripts:
        return 0
    if stage == "lint":
        return run_cmd(["shellcheck", *rel_scripts], ROOT_DIR)
    if stage == "validate":
        for s in scripts:
            if "set -euo pipefail" not in s.read_text(encoding="utf-8"):
                print(f"[clean_workspace] 'set -euo pipefail' ausente em {s.name}.")
                return 1
        return 0
    if stage == "security":
        for s in scripts:
            if _SENSITIVE_KEY_RE.search(s.read_text(encoding="utf-8")):
                print(f"[clean_workspace] Possivel segredo em {s.name}.")
                return 1
        return 0
    if stage in {"test", "build"}:
        for s in rel_scripts:
            rc = run_cmd(["bash", "-n", s], ROOT_DIR)
            if rc != 0:
                return rc
        return 0
    return 0


def run_json(stage: str) -> int:
    files = [f for f in iter_project_files(".json") if f.name != "tsconfig.json"]
    if stage in {"lint", "validate", "build"}:
        for f in files:
            try:
                json.loads(f.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                print(f"[clean_workspace] JSON invalido em {f}: {exc}")
                return 1
        return 0
    if stage == "security":
        for f in files:
            if _SENSITIVE_KEY_RE.search(f.read_text(encoding="utf-8")):
                print(f"[clean_workspace] Possivel segredo em {f}.")
                return 1
        return 0
    if stage == "test":
        pkg = json.loads((FRONTEND_DIR / "package.json").read_text(encoding="utf-8"))
        if "build" not in pkg.get("scripts", {}) or "lint" not in pkg.get(
            "scripts", {}
        ):
            print(
                "[clean_workspace] Scripts obrigatorios ausentes em frontend/package.json."
            )
            return 1
        return 0
    return 0


def run_yaml(stage: str) -> int:
    files = iter_project_files(".yml", ".yaml")
    rel_files = [f.relative_to(ROOT_DIR).as_posix() for f in files]
    py = resolve_backend_python()
    if stage == "lint":
        return run_cmd(
            [py, "-m", "yamllint", "-c", ".yamllint.yaml", *rel_files], ROOT_DIR
        )
    if stage in {"validate", "build"}:
        for rel_path in rel_files:
            rc = run_cmd(
                [
                    py,
                    "-c",
                    "import sys, yaml; yaml.safe_load(open(sys.argv[1], encoding='utf-8'))",
                    rel_path,
                ],
                ROOT_DIR,
            )
            if rc != 0:
                return rc
        return 0
    if stage == "security":
        for f in files:
            if _SENSITIVE_KEY_RE.search(f.read_text(encoding="utf-8")):
                print(f"[clean_workspace] Possivel segredo em {f}.")
                return 1
        return 0
    if stage == "test":
        ci_text = (ROOT_DIR / ".github" / "workflows" / "ci.yml").read_text(
            encoding="utf-8"
        )
        if "jobs:" not in ci_text:
            return 1
        return 0
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Bidirectional Clean Workspace & CI/CD Runner"
    )
    parser.add_argument(
        "--area",
        default="python",
        choices=[
            "python",
            "typescript",
            "react",
            "nextjs",
            "tailwind",
            "docker",
            "shell",
            "scripts",
            "json",
            "yaml",
            "workflows",
            "github",
            "all",
        ],
    )
    parser.add_argument(
        "--stage",
        required=True,
        choices=["lint", "validate", "security", "test", "pytest", "build", "clean"],
    )
    parser.add_argument("--coverage-fail-under", type=int, choices=(100,), default=100)
    args = parser.parse_args()
    if args.stage == "pytest":
        args.stage = "test"
    if args.area == "all" and args.stage != "clean":
        parser.error("Use make ci-quality para executar os gates de todas as áreas.")

    if args.area in {"workflows", "github"}:
        if args.stage == "lint":
            return run_cmd(["actionlint", ".github/workflows/ci.yml"], ROOT_DIR)
        if args.stage == "validate":
            py = resolve_backend_python()
            return run_cmd(
                [py, "-m", "pre_commit", "validate-config", ".pre-commit-config.yaml"],
                ROOT_DIR,
            )
        return 0

    dispatch = {
        "python": lambda: run_python(args.stage, args.coverage_fail_under),
        "typescript": lambda: run_typescript(args.stage),
        "react": lambda: run_react(args.stage),
        "nextjs": lambda: run_nextjs(args.stage),
        "tailwind": lambda: run_tailwind(args.stage),
        "docker": lambda: run_docker(args.stage),
        "shell": lambda: run_shell(args.stage),
        "scripts": lambda: run_shell(args.stage),
        "json": lambda: run_json(args.stage),
        "yaml": lambda: run_yaml(args.stage),
    }

    if args.area == "all" and args.stage == "clean":
        return run_python("clean", args.coverage_fail_under) or run_nextjs("clean")

    return dispatch[args.area]()


if __name__ == "__main__":
    raise SystemExit(main())
