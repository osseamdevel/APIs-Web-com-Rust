#!/usr/bin/env python3
"""Gera `src/` (formato mdBook) a partir de `content/` (formato Zola).

- Remove o front matter TOML (+++ ... +++) e transforma o `title` num
  título de nível 1 (`# Título`), que é o que o mdBook espera.
- Gera o `SUMMARY.md` ordenando por `weight` (e depois por nome de ficheiro).
- Subpastas viram capítulos aninhados; `_index.md` é a página do capítulo-pai.
- Ficheiros que não são .md (imagens, etc.) são copiados tal como estão.
- Ficheiros com `draft = true` são ignorados.
- Capítulos SEM número (prefácio, motivação, apêndices): ficheiros na raiz de
  `content/` cujo nome começa por `00-`, ou com `unnumbered = true` em `[extra]`.
  Para forçar o contrário, usa `unnumbered = false`. Têm de ficar antes (prefixo)
  ou depois (sufixo) de todos os capítulos numerados; o script avisa se não ficarem.

`src/` é sempre apagado e recriado: nunca edites nada lá. Edita em `content/`.
"""
import re
import shutil
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
SRC = ROOT / "src"

FRONT = re.compile(r"\A\+\+\+[ \t]*\r?\n(.*?)\r?\n\+\+\+[ \t]*\r?\n", re.S)
H1 = re.compile(r"^#[ \t]+\S", re.M)
warnings: list[str] = []


def parse(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    m = FRONT.match(text)
    if not m:
        return {}, text
    try:
        meta = tomllib.loads(m.group(1))
    except tomllib.TOMLDecodeError as e:
        sys.exit(f"Front matter inválido em {path.relative_to(ROOT)}: {e}")
    return meta, text[m.end():]


def title_of(meta: dict, body: str, path: Path) -> str:
    if meta.get("title"):
        return str(meta["title"])
    m = re.search(r"^#[ \t]+(.+)$", body, re.M)
    if m:
        return m.group(1).strip()
    return path.stem.replace("-", " ").strip().capitalize()


def lint(body: str, rel: Path) -> None:
    if "@/" in body:
        warnings.append(f"{rel}: link interno do Zola (`@/...`) não funciona no mdBook")
    if "{%" in body:
        warnings.append(f"{rel}: shortcode do Zola (`{{% ... %}}`) não é suportado")


def convert(path: Path) -> tuple[dict, str]:
    meta, body = parse(path)
    body = body.lstrip("\r\n")
    title = title_of(meta, body, path)
    # Só adiciona H1 se o ficheiro ainda não começar por um.
    first_line = body.split("\n", 1)[0]
    if not re.match(r"#[ \t]+\S", first_line):
        body = f"# {title}\n\n{body}"
    lint(body, path.relative_to(CONTENT))
    return meta, body


def is_unnumbered(meta: dict, f: Path) -> bool:
    """Capítulo sem número: só é possível na raiz de content/."""
    if f.parent != CONTENT:
        return False
    flag = meta.get("extra", {}).get("unnumbered")
    if isinstance(flag, bool):
        return flag
    return f.name.startswith("00-")


def weight(meta: dict) -> int:
    w = meta.get("weight", 10**9)
    return w if isinstance(w, int) else 10**9


def build_level(directory: Path, depth: int) -> list[str]:
    """Devolve as linhas do SUMMARY para uma pasta (sem o `_index.md` dela)."""
    items: list[tuple[int, str, list[str], bool]] = []
    pad = "    " * depth

    for f in directory.iterdir():
        if f.name.startswith("."):
            continue
        if f.is_file() and f.suffix == ".md" and f.name != "_index.md":
            meta, _ = parse(f)
            if meta.get("draft") is True:
                continue
            rel = f.relative_to(CONTENT).as_posix()
            title = title_of(meta, parse(f)[1], f)
            if is_unnumbered(meta, f):
                line = f"[{title}]({rel})"  # sem "- ": o mdBook não numera
                items.append((weight(meta), f.name, [line], True))
            else:
                items.append((weight(meta), f.name, [f"{pad}- [{title}]({rel})"], False))
        elif f.is_dir():
            idx = f / "_index.md"
            meta, body = parse(idx) if idx.exists() else ({}, "")
            if meta.get("draft") is True:
                continue
            title = title_of(meta, body, idx if idx.exists() else f / f.name)
            if idx.exists():
                head = f"{pad}- [{title}]({idx.relative_to(CONTENT).as_posix()})"
            else:
                head = f"{pad}- [{title}]()"  # capítulo rascunho (sem página)
            children = build_level(f, depth + 1)
            if children or idx.exists():
                items.append((weight(meta), f.name, [head, *children], False))

    items.sort(key=lambda t: (t[0], t[1]))
    if depth == 0:
        check_order(items)
    return [line for _, _, lines, _u in items for line in lines]


def check_order(items: list) -> None:
    """O mdBook exige: sem número (prefixo) -> numerados -> sem número (sufixo)."""
    seen_numbered = False
    suffix_start = None  # primeiro capítulo sem número depois de numerados
    for _w, name, _lines, unnumbered in items:
        if unnumbered:
            if seen_numbered and suffix_start is None:
                suffix_start = name
        else:
            if suffix_start is not None:
                sys.exit(
                    f"Ordem inválida: o capítulo sem número '{suffix_start}' fica no "
                    "meio de capítulos numerados. Ajusta o `weight` para ele ficar no "
                    "início ou no fim."
                )
            seen_numbered = True


def write_sources() -> None:
    if SRC.exists():
        shutil.rmtree(SRC)
    for f in sorted(CONTENT.rglob("*")):
        if f.is_dir() or any(p.startswith(".") for p in f.relative_to(CONTENT).parts):
            continue
        out = SRC / f.relative_to(CONTENT)
        out.parent.mkdir(parents=True, exist_ok=True)
        if f.suffix == ".md":
            meta, body = convert(f)
            if meta.get("draft") is True:
                continue
            out.write_text(body, encoding="utf-8")
        else:
            shutil.copy2(f, out)


def write_summary() -> None:
    lines = ["# Sumário", ""]
    root_idx = CONTENT / "_index.md"
    if root_idx.exists():
        meta, body = parse(root_idx)
        lines += [f"[{title_of(meta, body, root_idx)}](_index.md)", ""]
    lines += build_level(CONTENT, 0)
    (SRC / "SUMMARY.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    if not CONTENT.is_dir() or not any(CONTENT.rglob("*.md")):
        sys.exit("Não há ficheiros .md em content/.")
    write_sources()
    write_summary()
    n = len(list(SRC.rglob("*.md"))) - 1
    print(f"OK: {n} capítulo(s) gerado(s) em src/")
    for w in warnings:
        print(f"AVISO: {w}", file=sys.stderr)


if __name__ == "__main__":
    main()