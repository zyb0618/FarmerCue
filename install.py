"""Install ShotSpeak into one existing project. Python 3.9+, no network or packages."""

import argparse
import ast
import sys
from pathlib import Path


ROOTS = {
    "codex": ".agents",
    "antigravity": ".agents",
    "claude-code": ".claude",
    "cursor": ".cursor",
    "opencode": ".opencode",
    "agents": ".agents",
}
NAMES = ("shotspeak",) + tuple(
    "shotspeak-" + part
    for part in "adapt continuity motion research review story translate visual".split()
)
FILES = ("SKILL.md", "agents/openai.yaml")
SOURCE = Path(__file__).resolve().parent / "skills"


def guard(path):
    """Never follow a link or Windows junction below the chosen project."""
    if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
        raise ValueError(f"Link or junction, leaving untouched: {path}")
    if sys.platform == "win32" and path.exists():
        # On Python <3.12 Path.is_junction is not available.
        if path.lstat().st_file_attributes & 0x400:
            raise ValueError(f"Reparse point, leaving untouched: {path}")


def directory(path):
    guard(path)
    if path.exists() and not path.is_dir():
        raise ValueError(f"Expected a directory: {path}")


def read_skill(folder):
    directory(folder)
    directory(folder / "agents")
    files = FILES
    if folder.name == "shotspeak":
        directory(folder / "scripts")
        files += ("scripts/check_delivery.py",)
    result = {}
    for name in files:
        path = folder / name
        guard(path)
        if not path.is_file():
            raise ValueError(f"Missing or invalid file: {path}")
        result[name] = path.read_bytes()
    return result


def validate_checker(content):
    # Compile without executing the downloaded module or creating bytecode files.
    filename = "scripts/check_delivery.py"
    try:
        tree = ast.parse(content.decode("utf-8-sig"), filename)
        compile(tree, filename, "exec")
    except (SyntaxError, ValueError) as exc:
        raise ValueError(f"Invalid {filename}: {exc}") from exc
    functions = {node.name for node in tree.body if isinstance(node, ast.FunctionDef)}
    if not {"inspect", "main"}.issubset(functions):
        raise ValueError(f"Missing required functions in {filename}")


def load_package():
    directory(SOURCE)
    package = {}
    for name in NAMES:
        data = read_skill(SOURCE / name)
        if name == "shotspeak":
            validate_checker(data["scripts/check_delivery.py"])
        lines = data["SKILL.md"].decode("utf-8-sig").splitlines()
        if (len(lines) < 5 or lines[0] != "---" or lines[1] != f"name: {name}"
                or not lines[2].startswith("description: ") or lines[3] != "---"):
            raise ValueError(f"Unexpected SKILL.md header: {name}")
        if f"${name} " not in data["agents/openai.yaml"].decode("utf-8"):
            raise ValueError(f"Missing invocation in agents/openai.yaml: {name}")
        package[name] = data
    return package


def missing_skills(target, package):
    directory(target.parent)
    directory(target)
    missing = []
    for name, expected in package.items():
        folder = target / name
        directory(folder)
        if not folder.exists():
            missing.append(name)
        elif read_skill(folder) != expected:
            raise ValueError(f"Local version differs, refusing to overwrite: {folder}")
    return missing


def write_missing(target, package, missing):
    # Only create absent directories and files. Keep all existing user content.
    created = []
    try:
        for parent in (target.parent, target):
            directory(parent)
            if not parent.exists():
                parent.mkdir()
                created.append(parent)
        for name in missing:
            folder = target / name
            parents = [folder, folder / "agents"]
            if name == "shotspeak":
                parents.append(folder / "scripts")
            for directory_path in parents:
                directory_path.mkdir()
                created.append(directory_path)
            for rel, content in package[name].items():
                path = folder / rel
                with path.open("xb") as out:
                    created.append(path)
                    out.write(content)
        if missing_skills(target, package):
            raise ValueError("An installed skill disappeared during verification")
    except BaseException:
        for path in reversed(created):
            try:
                guard(path)
                if path.is_dir():
                    path.rmdir()
                else:
                    path.unlink()
            except (OSError, ValueError):
                print(f"Check incomplete installation at {path}", file=sys.stderr)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent", required=True, choices=ROOTS)
    parser.add_argument("--project", type=Path, default=Path.cwd(),
                        help="existing project root (default: current directory)")
    parser.add_argument("--check", action="store_true", help="verify without writing")
    args = parser.parse_args()
    project = args.project.expanduser().resolve(strict=True)
    if not project.is_dir():
        raise ValueError(f"Project is not a directory: {project}")
    target = project / ROOTS[args.agent] / "skills"
    package = load_package()
    missing = missing_skills(target, package)
    if args.check and missing:
        raise ValueError(f"Missing in {target}: " + ", ".join(missing))
    if missing:
        write_missing(target, package, missing)
    print(f"ShotSpeak | {target}")
    print(f"Verified 9/9 skills ({sum(map(len, package.values()))} files) | installed {len(missing)} | "
          f"unchanged {len(package) - len(missing)}")
    print("File check only. Check host discovery separately.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError) as exc:
        sys.exit(f"ShotSpeak: {exc}")
