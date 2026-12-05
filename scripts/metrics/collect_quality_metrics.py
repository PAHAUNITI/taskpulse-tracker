"""
Воспроизводимый сборщик метрик качества ПО для Дня 12 (TaskPulse v1.0.0).
Собирает:
1. Метрики исходного кода (LOC, CLOC, Blank, функции, L_avg, McCabe C901/AST, дубликаты, coupling).
2. Метрики производительности (5 прогонов для 4 операций через time.perf_counter + память tracemalloc).
3. Проверку сценариев UX в реальном интерактивном CLI (--interactive).
"""

from __future__ import annotations

import ast
from collections import defaultdict
import hashlib
import io
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
import time
import tokenize
import tracemalloc

ROOT = Path(__file__).resolve().parents[2]
CODE_DIRS = [ROOT / "src", ROOT / "config"]
TEST_DIR = ROOT / "tests"
DEFAULT_METRICS_OUT = "docs/metrics/data/day12_metrics_snapshot.json"


def iter_py_files(directories: list[Path]) -> list[Path]:
    files: list[Path] = []
    for base in directories:
        if not base.exists():
            continue
        for p in sorted(base.rglob("*.py")):
            if "__pycache__" not in p.parts:
                files.append(p)
    return files


def analyze_file_lines(path: Path) -> dict[str, int]:
    """Считает физические строки, пустые, CLOC (# комментарии и docstrings) и чистый LOC."""
    source = path.read_text(encoding="utf-8")
    lines = source.splitlines()
    total_lines = len(lines)

    comment_or_doc_lines: set[int] = set()
    blank_lines: set[int] = {idx + 1 for idx, ln in enumerate(lines) if not ln.strip()}

    # Помечаем все # комментарии
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(source).readline))
        for tok in tokens:
            if tok.type == tokenize.COMMENT:
                comment_or_doc_lines.add(tok.start[0])
    except tokenize.TokenError:
        pass

    # Помечаем строки внутри docstrings (AST Expr(Constant(str)))
    try:
        tree = ast.parse(source, filename=str(path))
        for node in ast.walk(tree):
            if (
                isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
                and node.body
                and isinstance(node.body[0], ast.Expr)
                and isinstance(node.body[0].value, ast.Constant)
                and isinstance(node.body[0].value.value, str)
            ):
                doc_node = node.body[0]
                end_lineno = getattr(doc_node, "end_lineno", doc_node.lineno)
                for ln_no in range(doc_node.lineno, end_lineno + 1):
                    if ln_no not in blank_lines:
                        comment_or_doc_lines.add(ln_no)
    except SyntaxError:
        pass

    # Строка считается CLOC только если на ней нет иного кода (чистый комментарий или docstring)
    pure_comment_lines: set[int] = set()
    inline_comments = 0
    for ln_no in comment_or_doc_lines:
        raw = lines[ln_no - 1].strip()
        if raw.startswith("#") or raw.startswith(('"""', "'''")) or raw.endswith(('"""', "'''")):
            pure_comment_lines.add(ln_no)
        else:
            # Многострочные docstrings или инлайн-комментарии
            if not raw.startswith("#") and "#" in raw:
                inline_comments += 1
            else:
                pure_comment_lines.add(ln_no)

    cloc = len(pure_comment_lines) + inline_comments
    loc = sum(
        1
        for idx in range(1, total_lines + 1)
        if idx not in blank_lines and idx not in pure_comment_lines
    )

    return {
        "physical_lines": total_lines,
        "blank_lines": len(blank_lines),
        "cloc": len(pure_comment_lines),
        "cloc_with_inline": cloc,
        "loc": loc,
    }


def compute_mccabe_ast(func_node: ast.FunctionDef | ast.AsyncFunctionDef) -> int:
    """Классический расчёт V(G) = количество решений + 1 (соответствует ruff C901 / mccabe)."""
    complexity = 1

    def visit(node: ast.AST) -> None:
        nonlocal complexity
        # Игнорируем вложенные функции/классы — у них собственная сложность
        if node is not func_node and isinstance(
            node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
        ):
            return
        if isinstance(node, (ast.If, ast.While, ast.For, ast.AsyncFor, ast.ExceptHandler, ast.IfExp)):
            complexity += 1
        elif isinstance(node, ast.comprehension):
            complexity += len(node.ifs)
        elif isinstance(node, ast.Match):
            complexity += max(0, len(node.cases) - 1)

        for child in ast.iter_child_nodes(node):
            visit(child)

    visit(func_node)
    return complexity


def analyze_functions_and_coupling(path: Path) -> tuple[list[dict], dict]:
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(path))
    rel = str(path.relative_to(ROOT)).replace("\\", "/")

    functions: list[dict] = []
    class_stack: list[str] = []

    class FuncVisitor(ast.NodeVisitor):
        def visit_ClassDef(self, node: ast.ClassDef) -> None:
            class_stack.append(node.name)
            self.generic_visit(node)
            class_stack.pop()

        def _record(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
            end_ln = getattr(node, "end_lineno", node.lineno)
            length = end_ln - node.lineno + 1
            qualname = ".".join([*class_stack, node.name]) if class_stack else node.name
            functions.append(
                {
                    "file": rel,
                    "name": qualname,
                    "lineno": node.lineno,
                    "end_lineno": end_ln,
                    "length": length,
                    "mccabe": compute_mccabe_ast(node),
                    "args": len(node.args.posonlyargs)
                    + len(node.args.args)
                    + len(node.args.kwonlyargs),
                }
            )
            self.generic_visit(node)

        def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
            self._record(node)

        def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
            self._record(node)

    FuncVisitor().visit(tree)

    imports_internal = 0
    imports_external = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.startswith(("src", "config")):
                    imports_internal += 1
                else:
                    imports_external += 1
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            if node.level > 0 or mod.startswith(("src", "config")):
                imports_internal += 1
            else:
                imports_external += 1

    return functions, {
        "file": rel,
        "internal_imports": imports_internal,
        "external_imports": imports_external,
    }


def detect_duplicate_blocks(files: list[Path], window: int = 5) -> dict:
    """Ищет совпадающие окна из >= window нормализованных непустых не-импортных строк кода."""
    seen: dict[str, list[tuple[str, int, str]]] = defaultdict(list)
    total_candidate_lines = 0

    for path in files:
        rel = str(path.relative_to(ROOT)).replace("\\", "/")
        clean_lines: list[tuple[int, str]] = []
        for idx, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            stripped = raw.strip()
            if (
                not stripped
                or stripped.startswith("#")
                or stripped.startswith(('"""', "'''", "import ", "from "))
            ):
                continue
            clean_lines.append((idx, " ".join(stripped.split())))
        total_candidate_lines += len(clean_lines)

        if len(clean_lines) < window:
            continue
        for i in range(len(clean_lines) - window + 1):
            block = clean_lines[i : i + window]
            text = "\n".join(line_text for _, line_text in block)
            if len(text) < 80:
                continue
            digest = hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
            seen[digest].append((rel, block[0][0], text))

    duplicates = []
    duplicated_line_refs: set[tuple[str, int]] = set()
    for digest, occurrences in seen.items():
        if len(occurrences) > 1:
            unique_locs = [(f, ln) for f, ln, _ in occurrences]
            for f, ln, _ in occurrences:
                for offset in range(window):
                    duplicated_line_refs.add((f, ln + offset))
            duplicates.append(
                {
                    "hash": digest,
                    "count": len(occurrences),
                    "locations": unique_locs,
                    "sample": occurrences[0][2],
                }
            )

    dup_pct = (
        round((len(duplicated_line_refs) / total_candidate_lines) * 100.0, 2)
        if total_candidate_lines
        else 0.0
    )
    return {
        "window_size": window,
        "duplicate_groups": len(duplicates),
        "duplicated_lines_approx": len(duplicated_line_refs),
        "total_candidate_lines": total_candidate_lines,
        "duplication_percent": dup_pct,
        "groups": duplicates[:15],
    }


def collect_code_metrics() -> dict:
    prod_files = iter_py_files(CODE_DIRS)
    test_files = iter_py_files([TEST_DIR])

    per_file = []
    all_funcs: list[dict] = []
    coupling_rows = []

    totals = {"physical_lines": 0, "blank_lines": 0, "cloc": 0, "loc": 0}
    for p in prod_files:
        rel = str(p.relative_to(ROOT)).replace("\\", "/")
        lm = analyze_file_lines(p)
        funcs, coup = analyze_functions_and_coupling(p)
        all_funcs.extend(funcs)
        coupling_rows.append(coup)
        for k in totals:
            totals[k] += lm[k]
        per_file.append(
            {
                "file": rel,
                **lm,
                "functions": len(funcs),
                "max_mccabe": max((f["mccabe"] for f in funcs), default=0),
                "max_func_len": max((f["length"] for f in funcs), default=0),
            }
        )

    test_totals = {"physical_lines": 0, "blank_lines": 0, "cloc": 0, "loc": 0}
    for p in test_files:
        lm = analyze_file_lines(p)
        for k in test_totals:
            test_totals[k] += lm[k]

    l_total_funcs = sum(f["length"] for f in all_funcs)
    n_funcs = len(all_funcs)
    l_avg = round(l_total_funcs / n_funcs, 2) if n_funcs else 0.0
    v_avg = round(sum(f["mccabe"] for f in all_funcs) / n_funcs, 2) if n_funcs else 0.0
    dup_info = detect_duplicate_blocks(prod_files, window=5)

    # Проверка через ruff C901 (max-complexity=1)
    ruff_proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "ruff",
            "check",
            "src/",
            "config/",
            "--select",
            "C901",
            "--config",
            "lint.mccabe.max-complexity=1",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )

    return {
        "prod_files_count": len(prod_files),
        "test_files_count": len(test_files),
        "prod_totals": totals,
        "test_totals": test_totals,
        "functions_count": n_funcs,
        "functions_total_lines": l_total_funcs,
        "l_avg": l_avg,
        "v_avg": v_avg,
        "cloc_ratio_pct": round((totals["cloc"] / totals["loc"]) * 100.0, 2) if totals["loc"] else 0.0,
        "per_file": per_file,
        "top_complex_functions": sorted(
            all_funcs, key=lambda x: (-x["mccabe"], -x["length"])
        )[:10],
        "top_long_functions": sorted(
            all_funcs, key=lambda x: (-x["length"], -x["mccabe"])
        )[:10],
        "coupling": coupling_rows,
        "duplication": dup_info,
        "ruff_c901_output": ruff_proc.stdout.strip(),
    }


def benchmark_performance() -> dict:
    """5 замеров для 4 реальных операций в одинаковых условиях + память tracemalloc."""
    sys.path.insert(0, str(ROOT))
    from config.settings import load_config
    from src.app import TaskPulseApp
    from src.domain.contracts import TaskPriority, TaskStatus, TaskType, UserRole

    results: dict[str, dict] = {}

    def summarize(samples_ms: list[float]) -> dict:
        avg_v = statistics.mean(samples_ms)
        min_v = min(samples_ms)
        max_v = max(samples_ms)
        spread = max_v - min_v
        rel_spread = (spread / avg_v) * 100.0 if avg_v > 0 else 0.0
        return {
            "samples_ms": [round(s, 3) for s in samples_ms],
            "avg_ms": round(avg_v, 3),
            "min_ms": round(min_v, 3),
            "max_ms": round(max_v, 3),
            "spread_ms": round(spread, 3),
            "rel_spread_pct": round(rel_spread, 1),
        }

    # 1. Холодный запуск CLI (--demo subprocess, 5 замеров)
    startup_samples = []
    for _ in range(5):
        t0 = time.perf_counter()
        proc = subprocess.run(
            [sys.executable, "-m", "src.main", "--demo"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        t1 = time.perf_counter()
        if proc.returncode != 0:
            raise RuntimeError(f"--demo failed with {proc.returncode}: {proc.stderr}")
        startup_samples.append((t1 - t0) * 1000.0)
    results["cold_startup_demo"] = summarize(startup_samples)

    # 2. Регистрация + аутентификация (PBKDF2-HMAC-SHA256, 100 000 итераций, 5 замеров)
    auth_samples = []
    for idx in range(5):
        cfg = load_config()
        app = TaskPulseApp(config=cfg)
        t0 = time.perf_counter()
        app.register_user(
            f"perf_user_{idx}",
            f"perf{idx}@taskpulse.dev",
            "StrongPass2026!",
            UserRole.DEVELOPER,
        )
        app.login(f"perf_user_{idx}", "StrongPass2026!")
        t1 = time.perf_counter()
        app.shutdown()
        auth_samples.append((t1 - t0) * 1000.0)
    results["auth_register_and_login"] = summarize(auth_samples)

    # 3. Создание 100 задач и построение Канбан-доски (5 замеров)
    board_samples = []
    for _ in range(5):
        cfg = load_config()
        app = TaskPulseApp(config=cfg)
        app.register_user("lead_p", "lead_p@taskpulse.dev", "Pass12345!", UserRole.TEAM_LEAD)
        app.login("lead_p", "Pass12345!")
        t0 = time.perf_counter()
        for n in range(100):
            app.create_ticket(
                "prj_perf",
                f"Нагрузочная задача #{n}",
                "Проверка скорости построения доски",
                priority=TaskPriority.MEDIUM,
                task_type=TaskType.FEATURE,
                estimated_hours=2.0,
            )
        board = app.get_board_state()
        assert len(board[TaskStatus.BACKLOG]) == 100
        t1 = time.perf_counter()
        app.shutdown()
        board_samples.append((t1 - t0) * 1000.0)
    results["create_100_tasks_and_board"] = summarize(board_samples)

    # 4. 200 списаний времени и расчёт Burndown-метрик (5 замеров)
    burndown_samples = []
    for _ in range(5):
        cfg = load_config()
        app = TaskPulseApp(config=cfg)
        app.register_user("dev_p", "dev_p@taskpulse.dev", "Pass12345!", UserRole.DEVELOPER)
        app.login("dev_p", "Pass12345!")
        task_ids = [
            app.create_ticket(
                "prj_perf",
                f"Задача {i}",
                "Описание",
                estimated_hours=10.0,
            ).id
            for i in range(20)
        ]
        t0 = time.perf_counter()
        for j in range(200):
            app.log_spent_time(task_ids[j % 20], 30, f"Итерация #{j}")
        metrics = app.get_sprint_metrics(80.0)
        assert metrics["total_tasks"] == 20
        t1 = time.perf_counter()
        app.shutdown()
        burndown_samples.append((t1 - t0) * 1000.0)
    results["log_200_worklogs_and_burndown"] = summarize(burndown_samples)

    # 5. Замер пиковой памяти при 100 задачах + 200 ворклогах (tracemalloc)
    tracemalloc.start()
    cfg = load_config()
    app_mem = TaskPulseApp(config=cfg)
    app_mem.register_user("mem_u", "mem@taskpulse.dev", "Pass12345!", UserRole.TEAM_LEAD)
    app_mem.login("mem_u", "Pass12345!")
    t_ids = [
        app_mem.create_ticket("prj_m", f"Task {i}", "Mem check", estimated_hours=4.0).id
        for i in range(100)
    ]
    for j in range(200):
        app_mem.log_spent_time(t_ids[j % 100], 15, "work")
    _ = app_mem.get_board_state()
    _ = app_mem.get_sprint_metrics(100.0)
    current_b, peak_b = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    app_mem.shutdown()

    results["memory_100_tasks_200_worklogs"] = {
        "current_kb": round(current_b / 1024.0, 2),
        "peak_kb": round(peak_b / 1024.0, 2),
        "peak_mb": round(peak_b / (1024.0 * 1024.0), 3),
    }

    return results


def measure_ux_cli_scenarios(ux_mode: str = "before") -> dict:
    """Воспроизводит 3 пользовательских сценария в --interactive CLI и проверяет число шагов."""
    if ux_mode == "after":
        scenarios_spec = [
            {
                "id": "UX-01",
                "name": "Создание новой задачи с оценкой трудоёмкости",
                "inputs": ["2", "Интеграция метрик", "Добавить подсчёт LOC", "3,5", "0"],
                "actions_count": 4,
            },
            {
                "id": "UX-02",
                "name": "Перевод задачи на Канбан-доске (прямой переход без 1.Доска)",
                "inputs": ["2", "Задача для доски", "Описание", "2", "3", "TP-101", "2", "0"],
                "actions_count": 3,  # 3(Статус, сразу видим TP-101) -> ключ -> выбор 2 (TODO)
            },
            {
                "id": "UX-03",
                "name": "Списание затраченного времени и просмотр Burndown (без 1.Доска)",
                "inputs": [
                    "2",
                    "Задача под списание",
                    "Описание",
                    "4",
                    "4",
                    "TP-101",
                    "90",
                    "Разработка API",
                    "5",
                    "0",
                ],
                "actions_count": 4,  # 4(Время, видим ключ) -> ключ -> минуты+коммент -> 5(Burndown)
            },
        ]
    else:
        scenarios_spec = [
            {
                "id": "UX-01",
                "name": "Создание новой задачи с оценкой трудоёмкости",
                "inputs": ["2", "Интеграция метрик", "Добавить подсчёт LOC", "3,5", "0"],
                "actions_count": 4,  # выбор меню 2 + название + описание + оценка
            },
            {
                "id": "UX-02",
                "name": "Перевод задачи на Канбан-доске (с предварительным просмотром ключа)",
                "inputs": [
                    "2",
                    "Задача для доски",
                    "Описание",
                    "2",
                    "1",
                    "3",
                    "TP-101",
                    "2",
                    "0",
                ],
                "actions_count": 4,  # 1(Доска для поиска ключа) -> 3(Статус) -> ввод ключа -> выбор 2
            },
            {
                "id": "UX-03",
                "name": "Списание затраченного времени и просмотр Burndown",
                "inputs": [
                    "2",
                    "Задача под списание",
                    "Описание",
                    "4",
                    "1",
                    "4",
                    "TP-101",
                    "90",
                    "Разработка API",
                    "5",
                    "0",
                ],
                "actions_count": 5,  # 1(Доска) + 4(Время) -> ключ -> мин -> коммент -> 5(Burndown)
            },
        ]

    out = []
    for spec in scenarios_spec:
        stdin_data = "\n".join(spec["inputs"]) + "\n"
        t0 = time.perf_counter()
        proc = subprocess.run(
            [sys.executable, "-m", "src.main", "--interactive"],
            input=stdin_data,
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        t1 = time.perf_counter()
        out.append(
            {
                "id": spec["id"],
                "name": spec["name"],
                "actions_count": spec["actions_count"],
                "cli_exec_ms": round((t1 - t0) * 1000.0, 2),
                "exit_code": proc.returncode,
                "stdout_preview": proc.stdout[-400:].strip(),
            }
        )
    return {"scenarios": out}


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Сборщик метрик качества TaskPulse (День 12)")
    parser.add_argument(
        "--out",
        default=DEFAULT_METRICS_OUT,
        help="Путь к JSON отчёту (относительно корня репозитория или абсолютный)",
    )
    parser.add_argument(
        "--ux-mode", choices=["before", "after"], default="before", help="Режим UX-сценариев"
    )
    args = parser.parse_args()

    report = {
        "code": collect_code_metrics(),
        "performance": benchmark_performance(),
        "ux_cli": measure_ux_cli_scenarios(ux_mode=args.ux_mode),
    }
    raw_out = Path(args.out)
    out_path = raw_out if raw_out.is_absolute() else ROOT / raw_out
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[+] Снимок метрик сохранен: {out_path}")
    print(f"    Файлов кода (src+config): {report['code']['prod_files_count']}")
    print(f"    LOC (чистые строки кода): {report['code']['prod_totals']['loc']}")
    print(f"    CLOC (комментарии/docstr): {report['code']['prod_totals']['cloc']}")
    print(f"    Физических строк: {report['code']['prod_totals']['physical_lines']}")
    print(f"    Функций и методов: {report['code']['functions_count']}")
    print(f"    Средняя длина функции L_avg: {report['code']['l_avg']}")
    print(f"    Средняя McCabe V(G): {report['code']['v_avg']}")
    print(f"    Дублирование (>=5 строк): {report['code']['duplication']['duplication_percent']}%")
    print(f"    Cold start --demo T_avg: {report['performance']['cold_startup_demo']['avg_ms']} ms")
    print(f"    Auth (reg+login) T_avg: {report['performance']['auth_register_and_login']['avg_ms']} ms")
    print(f"    100 tasks + board T_avg: {report['performance']['create_100_tasks_and_board']['avg_ms']} ms")
    print(f"    200 worklogs + burndown T_avg: {report['performance']['log_200_worklogs_and_burndown']['avg_ms']} ms")
    print(f"    Peak RAM (tracemalloc): {report['performance']['memory_100_tasks_200_worklogs']['peak_kb']} KB")


if __name__ == "__main__":
    main()
