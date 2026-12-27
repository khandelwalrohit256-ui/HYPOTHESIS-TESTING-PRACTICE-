"""Execute all active notebook code cells in sequence (not a Jupyter kernel)."""
from pathlib import Path
import argparse
import ast
import contextlib
import io
import json
import os
import warnings

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-output", action="store_true", help="Save actual captured stdout")
    args = parser.parse_args()
    previous = Path.cwd()
    os.chdir(ROOT)
    total = 0
    try:
        for path in sorted((ROOT / "notebooks").glob("*.ipynb")):
            notebook = json.loads(path.read_text())
            assert notebook["nbformat"] == 4
            namespace = {"__name__":"__main__"}
            seen = set()
            count = 0
            for i,cell in enumerate(notebook["cells"],1):
                assert cell["id"] and cell["id"] not in seen
                seen.add(cell["id"])
                if cell["cell_type"] != "code":
                    continue
                source = "".join(cell["source"])
                assert source.strip()
                label = f"{path.name}:cell-{i}"
                code = compile(ast.parse(source,filename=label),label,"exec")
                with warnings.catch_warnings(), contextlib.redirect_stdout(io.StringIO()) as buffer:
                    warnings.simplefilter("error",FutureWarning)
                    warnings.simplefilter("error",DeprecationWarning)
                    exec(code,namespace)
                count += 1
                if args.write_output:
                    stdout = buffer.getvalue()
                    cell["execution_count"] = count
                    cell["outputs"] = [{"output_type":"stream","name":"stdout","text":stdout.splitlines(keepends=True)}] if stdout else []
            if args.write_output:
                path.write_text(json.dumps(notebook,ensure_ascii=False,indent=1)+"\n")
            total += count
            print(f"{path.name}: {count} code cells passed")
    finally:
        os.chdir(previous)
    assert total > 0
    print(f"Sequential execution passed: {total} code cells.")


if __name__ == "__main__":
    main()
