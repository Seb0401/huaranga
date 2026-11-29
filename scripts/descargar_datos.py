"""Descarga los materiales de Quipu en data/ sin dependencias externas."""

import argparse
import hashlib
import shutil
import tempfile
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPException
from pathlib import Path
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SITE = "https://hackatonquipu.com"
OPEN_QUIPU = (
    "https://raw.githubusercontent.com/open-quipu/quipus/"
    "00f56d77fd021ead55177dd046c34340638c2609"
)
FIGSHARE = "https://ndownloader.figshare.com/files"
OKR_ARCHIVE = "open-khipu-repository-2.1.0.zip"
OKR_URL = f"https://zenodo.org/records/18025748/files/{OKR_ARCHIVE}?download=1&source=huaranga"
OKR_API_URL = f"https://zenodo.org/api/records/18025748/files/{OKR_ARCHIVE}/content"


def sources(profile):
    """Devuelve (destino relativo a data/, URL, verificación) por archivo."""
    for line in (ROOT / "docs/open-quipu.sha256").read_text(encoding="ascii").splitlines():
        digest, upstream_path = line.split()
        if profile == "completo" or upstream_path.startswith("medium/"):
            destination = upstream_path.removeprefix("medium/")
            url = f"{OPEN_QUIPU}/{upstream_path}"
            if upstream_path == "medium/quipus.sqlite":
                url += "?raw=1"
            yield destination, url, f"sha256:{digest}"

    for name in ("README.md", "LICENSE", "LICENSE-OKR.txt", "SHA256SUMS"):
        yield f"fuentes/open-quipu/{name}", f"{OPEN_QUIPU}/{name}", "text"

    for name, kind in (
        ("quipus.sqlite", "sqlite"),
        ("quipus.csv", "csv"),
        ("cords.csv", "csv"),
        ("model_group_spacing.csv", "csv"),
        ("diagram-es.png", "png"),
        ("presentation.pdf", "pdf"),
    ):
        yield f"huanuco/{name}", f"{SITE}/recursos/huanuco/{name}", kind

    for name, upstream_path, kind in (
        ("bases.html", "bases", "html"),
        ("bases-y-reglas.md", "bases-y-reglas.md", "text"),
        ("portada.html", "", "html"),
        ("guia-reconstruir-un-quipu.pdf", "recursos/guia-reconstruir-un-quipu.pdf", "pdf"),
        ("quipu-brand-kit.zip", "brand/downloads/quipu-brand-kit.zip", "zip"),
    ):
        yield f"evento/{name}", f"{SITE}/{upstream_path}", kind

    if profile == "completo":
        yield (
            f"fuentes/okr/{OKR_ARCHIVE}",
            OKR_URL,
            "md5:c741d4d3bbdeba531f547d10f85e2925",
        )
        yield (
            "fuentes/historia/visita-chupaychu.html",
            "https://worldhistorycommons.org/report-general-inspection-chupaychu",
            "html",
        )
        yield (
            "fuentes/historia/murra-mita-y-waranqas.pdf",
            "https://www.chungara.cl/Vols/1983/Vol10/La_mit%27a_al_Tawaitinsuyu.pdf",
            "pdf",
        )
        for file_id, name, digest in (
            (62739274, "Khipu_Biblio_Cross_Reference_v09.xlsx", "5b0ae7dbf5ca94a5b6ad28a40269f9a7"),
            (62739277, "KBCR_v09__3_KhipuConnections.csv", "5ab833a289b79fe4c81e2574f88f321c"),
            (62739280, "KBCR_v09__2_Literature.csv", "873e107ac2df231480d0e95d24c00d11"),
            (62739283, "KBCR_v09__1_Note.csv", "de5ab786c765f58e19f443287e070e16"),
            (62739370, "Fig2_Connections.png", "9bf61609907d710c176c4e79eefe8538"),
            (62739373, "Fig3_PublicationsbyYear.png", "dbbb783ff53e19e1c5fe476f3ac125f3"),
            (62739376, "Fig4_FirstMentions.png", "fd0eaddf453214c11a2bc924c18731c4"),
            (62739379, "Fig10_Table.pdf", "e5668860b789155e2da9f84a6590ba59"),
            (62739382, "Fig11_SurveyGraph.png", "b02bbc2cef34794f7e9e25072ee1e782"),
            (62739385, "Supplementary Table 1. Revised Khipu Survey.pdf", "43436bbbd32f0beedaac983cfacd0532"),
        ):
            yield f"fuentes/kbcr/{name}", f"{FIGSHARE}/{file_id}", f"md5:{digest}"


def validate(path, check):
    if not path.is_file():
        return False
    with path.open("rb") as stream:
        if ":" in check:
            algorithm, expected = check.split(":", 1)
            return hashlib.file_digest(stream, algorithm).hexdigest() == expected
        header = stream.read(512)
    stripped = header.removeprefix(b"\xef\xbb\xbf").lstrip()
    is_html = stripped.lower().startswith((b"<!doctype html", b"<html"))
    if check == "html":
        return is_html
    if check == "text":
        return bool(stripped) and not is_html
    if check == "csv":
        return bool(stripped) and not is_html and b"," in stripped.splitlines()[0]
    return header.startswith({
        "sqlite": b"SQLite format 3\x00",
        "png": b"\x89PNG\r\n\x1a\n",
        "pdf": b"%PDF-",
        "zip": b"PK\x03\x04",
    }[check])


def download(source, refresh):
    relative_path, url, check = source
    destination = DATA / relative_path
    if not refresh and validate(destination, check):
        return f"OK  {relative_path} (ya presente)"
    destination.parent.mkdir(parents=True, exist_ok=True)
    alternate_url = OKR_API_URL if url == OKR_URL else url
    for attempt, source_url in enumerate((url, alternate_url, url)):
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as output:
                temporary = Path(output.name)
                request = Request(source_url, headers={"User-Agent": "Huaranga/1.0 (Quipu research downloader)"})
                with urlopen(request, timeout=30) as response:
                    shutil.copyfileobj(response, output)
            if not validate(temporary, check):
                raise ValueError("la suma de control o el formato no coincide")
            temporary.replace(destination)
            return f"OK  {relative_path}"
        except (OSError, HTTPException, ValueError) as error:
            if attempt == 2:
                return f"ERROR  {relative_path} ({url}) — {error}"
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("perfil", nargs="?", choices=("principal", "completo"), default="principal")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--verificar", action="store_true", help="comprueba la copia local sin descargar")
    mode.add_argument("--actualizar", action="store_true", help="vuelve a descargar los archivos")
    args = parser.parse_args()
    resources = list(sources(args.perfil))

    if args.verificar:
        messages = [
            f"{'OK' if validate(DATA / target, check) else 'ERROR'}  {target}"
            for target, _, check in resources
        ]
    else:
        with ThreadPoolExecutor(max_workers=6) as pool:
            messages = list(pool.map(lambda source: download(source, args.actualizar), resources))

    for message in messages:
        print(message)
    failures = sum(message.startswith("ERROR") for message in messages)
    print(f"{len(messages) - failures}/{len(messages)} archivos verificados en {DATA}")
    return int(failures > 0)


if __name__ == "__main__":
    raise SystemExit(main())
