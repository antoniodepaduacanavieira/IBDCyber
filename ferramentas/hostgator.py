"""Publicação incremental via FTPS. Estado e cópias ficam fora da raiz pública."""
import ftplib
import io
import os
from pathlib import Path
import re
import ssl
import subprocess

BASE = "c2b0893807feb6f8312897907d09ab4a8c0cafe0"
STATE = "/.ibd-releases"
ROOT = "/public_html/"
HOME = ("pt/index.html", "en/index.html")


def git(*args):
    return subprocess.check_output(["git", *args])


def live(path):
    return subprocess.check_output([
        "curl", "-fsS", "--retry", "2", "--max-time", "90",
        "https://ibdcyber.org.br/" + path,
    ])


def read(ftp, path):
    buf = io.BytesIO()
    try:
        ftp.retrbinary("RETR " + path, buf.write, 131072)
    except ftplib.error_perm as exc:
        if str(exc).startswith("550") and "No such file" in str(exc):
            return None
        raise
    return buf.getvalue()


def put(ftp, path, data):
    ftp.storbinary("STOR " + path, io.BytesIO(data), 131072)
    if ftp.size(path) != len(data):
        raise RuntimeError("Tamanho divergente no envio")


def ensure_dir(ftp, path):
    try:
        ftp.mkd(path)
    except ftplib.error_perm:
        ftp.cwd(path)
        ftp.cwd("/")


def normal(data, path):
    if data is not None and path.endswith((".html", ".css", ".json", ".xml", ".js", ".txt", ".svg")):
        return data.replace(b"\r\n", b"\n")
    return data


def deploy(ftp, sha, run):
    for key in HOME:
        page = read(ftp, ROOT + key)
        if not page or page != live(key):
            raise RuntimeError("Pasta pública divergente")
    ensure_dir(ftp, STATE)
    marker = STATE + "/current"
    saved = read(ftp, marker)
    base = saved.decode() if saved else BASE
    if not re.fullmatch("[a-f0-9]{40}", base):
        raise RuntimeError("Referência inválida")
    git("merge-base", "--is-ancestor", base, sha)
    old = set(git("ls-tree", "-r", "--name-only", base + ":portal/dist").decode().splitlines())
    files = set(git("ls-tree", "-r", "--name-only", sha + ":portal/dist").decode().splitlines())
    if old - files:
        print("Arquivos retirados do projeto preservados no servidor:", len(old - files))
    changed = set(git("diff", "--name-only", base + ":portal/dist", sha + ":portal/dist").decode().splitlines())
    plan = []
    backup = STATE + "/" + run
    ensure_dir(ftp, backup)
    for name in sorted((changed & files) | set(HOME), key=lambda k: (k in HOME, k.endswith(".html"), k)):
        if not re.fullmatch(r"[a-zA-Z0-9_-][a-zA-Z0-9_./-]*", name) or ".." in name:
            raise ValueError("Caminho inválido")
        data = git("show", sha + ":portal/dist/" + name)
        remote = read(ftp, ROOT + name)
        if remote == data:
            continue
        previous = git("show", base + ":portal/dist/" + name) if name in old else None
        if normal(remote, name) != normal(previous, name):
            raise RuntimeError("Alteração externa em " + name)
        if remote is not None:
            put(ftp, backup + "/" + name.replace("/", "%2F"), remote)
        else:
            folder = ROOT.rstrip("/")
            for part in name.split("/")[:-1]:
                folder += "/" + part
                ensure_dir(ftp, folder)
        temp = ROOT + name + "." + run + ".part"
        put(ftp, temp, data)
        plan.append((name, temp, data))
    for name, temp, data in plan:
        ftp.rename(temp, ROOT + name)
        print("Publicado", name)
    for name, _, data in plan:
        if live(name) != data:
            raise RuntimeError("Conferência HTTPS falhou em " + name)
    put(ftp, backup + "/ref", sha.encode())
    ftp.rename(backup + "/ref", marker)
    print("Produção verificada por HTTPS. Arquivos publicados:", len(plan))


if __name__ == "__main__":
    sha = os.environ["GITHUB_SHA"]
    run = os.environ["GITHUB_RUN_ID"] + "-" + os.environ["GITHUB_RUN_ATTEMPT"]
    if os.environ["GITHUB_REF"] != "refs/heads/master" or not re.fullmatch(r"\d+-\d+", run):
        raise RuntimeError("Execução fora da produção")
    if git("rev-parse", "HEAD").decode().strip() != sha:
        raise RuntimeError("Versão divergente")
    with ftplib.FTP_TLS(context=ssl.create_default_context(), timeout=45) as ftp:
        ftp.connect("ftp.ibdcyber.org.br")
        ftp.host = "br782.hostgator.com.br"
        ftp.auth()
        ftp.login(os.environ.pop("FTPS_USER"), os.environ.pop("FTPS_PASSWORD"))
        ftp.prot_p()
        deploy(ftp, sha, run)
