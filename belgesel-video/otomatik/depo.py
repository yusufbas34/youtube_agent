"""Proje deposu: GitHub'daki 'belgesel-projeler' dalı (REST API). Railway'deki bot projeyi ve
Telegram'dan gelen resimleri buraya yazar; GitHub Actions üretimi buradan okur.
Gerekli: GITHUB_TOKEN (bu repoda Contents + Actions yazma izinli ince ayarlı token)."""
import base64, json, os
import requests

REPO = os.environ.get("BELGESEL_REPO", "yusufbas34/youtube_agent")
DAL = os.environ.get("BELGESEL_DAL", "belgesel-projeler")
API = f"https://api.github.com/repos/{REPO}"


def _h():
    tok = os.environ.get("GITHUB_TOKEN", "")
    if not tok:
        raise RuntimeError("GITHUB_TOKEN tanımlı değil (Railway değişkenlerine eklenmeli).")
    return {"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}


def _sha(yol: str):
    r = requests.get(f"{API}/contents/{yol}", params={"ref": DAL}, headers=_h(), timeout=30)
    return r.json().get("sha") if r.status_code == 200 else None


def yaz(yol: str, veri: bytes, mesaj: str):
    govde = {"message": mesaj, "content": base64.b64encode(veri).decode(), "branch": DAL}
    sha = _sha(yol)
    if sha:
        govde["sha"] = sha
    r = requests.put(f"{API}/contents/{yol}", json=govde, headers=_h(), timeout=120)
    if r.status_code not in (200, 201):
        raise RuntimeError(f"GitHub'a yazılamadı ({r.status_code}): {r.text[:200]}")


def oku(yol: str) -> bytes | None:
    r = requests.get(f"{API}/contents/{yol}", params={"ref": DAL}, headers={**_h(), "Accept": "application/vnd.github.raw"}, timeout=60)
    return r.content if r.status_code == 200 else None


def listele(klasor: str) -> list[str]:
    r = requests.get(f"{API}/contents/{klasor}", params={"ref": DAL}, headers=_h(), timeout=30)
    return [x["name"] for x in r.json()] if r.status_code == 200 and isinstance(r.json(), list) else []


def json_yaz(yol: str, veri, mesaj: str):
    yaz(yol, json.dumps(veri, ensure_ascii=False, indent=1).encode(), mesaj)


def json_oku(yol: str, varsayilan=None):
    v = oku(yol)
    return json.loads(v) if v else varsayilan


def uretimi_baslat(slug: str):
    r = requests.post(f"{API}/actions/workflows/belgesel.yml/dispatches", headers=_h(), timeout=30,
                      json={"ref": "main", "inputs": {"slug": slug}})
    if r.status_code != 204:
        raise RuntimeError(f"Üretim başlatılamadı ({r.status_code}): {r.text[:200]}")
