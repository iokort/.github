"""Comprueba los recursos compartidos de la organización sin acceder a la red."""

from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / "workflow-templates"
FORMS = ROOT / ".github" / "ISSUE_TEMPLATE"


def required(path):
    if not path.is_file() or not path.read_text(encoding="utf-8").strip():
        raise ValueError(f"Falta contenido en {path}")
    return path.read_text(encoding="utf-8")


for name in ("profile/README.md", "README.md", "CODE_OF_CONDUCT.md", "SECURITY.md",
             "SUPPORT.md", "CONTRIBUTING.md", ".github/PULL_REQUEST_TEMPLATE.md"):
    required(ROOT / name)

for readme in ROOT.rglob("*.md"):
    source = required(readme)
    for target in re.findall(r'href="([^"]+)"|\]\(([^)]+)\)', source):
        link = (target[0] or target[1]).split("#")[0]
        if link and not link.startswith(("https://", "mailto:")):
            path = (readme.parent / link).resolve()
            if not path.is_relative_to(ROOT) or not path.exists():
                raise ValueError(f"{readme.name} apunta a una ruta inválida: {link}")

required(FORMS / "config.yml")
for form in ("01-error.yml", "02-mejora.yml"):
    source = required(FORMS / form)
    if not all(line in source for line in ("name:", "description:", "body:", "required: true")):
        raise ValueError(f"Formulario incompleto: {form}")

for stem in ("iokort-dotnet", "iokort-node", "iokort-flutter"):
    required(TEMPLATES / f"{stem}.yml")

for workflow in TEMPLATES.glob("*.yml"):
    data = json.loads(required(workflow.with_suffix(".properties.json")))
    if not data["name"] or not data["description"]:
        raise ValueError(f"Metadatos incompletos para {workflow}")
    for pattern in data["filePatterns"]:
        re.compile(pattern)
    source = required(workflow)
    if "$default-branch" not in source or "contents: read" not in source:
        raise ValueError(f"Revisa la rama y los permisos de {workflow}")
    for ref in re.findall(r"uses:\s*(\S+)", source):
        if not re.fullmatch(r"[\w./-]+@[0-9a-f]{40}", ref):
            raise ValueError(f"Fija la acción a una revisión concreta: {ref}")
    print(f"OK  {data['name']}")

print("Recursos de la comunidad verificados")
