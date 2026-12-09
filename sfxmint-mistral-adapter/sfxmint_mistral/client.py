"""Client SFXMint pour l'environnement Mistral.

Utilise la VRAIE API REST de SFXMint (https://sfxmint.com) — aucune bibliothèque
imitée, aucun son inventé. La bibliothèque SFXMint est la seule source de sons ;
si aucun bruitage ne convient, le client le signale (library_fit, closest) au lieu
d'en fabriquer un.

Limites officielles (https://sfxmint.com/api/docs) :
- Recherche / rôles / sets : sans clé, 20 requêtes/jour par réseau (100/jour avec clé gratuite).
- Téléchargements via l'API : clé gratuite obligatoire (sfxmint.com/dashboard/keys),
  3 sons/jour et 10/mois via API/MCP ; 429 download_limit sinon, avec flux de
  connexion (connect_url + user_code + poll_url) pour créer/lier un compte.
- Sons de la bibliothèque : CC0 1.0. Jamais de musique, jamais de voix.

Chaque appel est journalisé dans le fichier de quotas pour rester sous les limites.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

BASE = "https://sfxmint.com"
UA = "cortex-quality-system/1.0 (Mistral adapter)"
QUOTAS = Path(os.environ.get("SFXMINT_QUOTAS", "quality-history/sfxmint_quotas.json"))
CACHE = Path(os.environ.get("SFXMINT_CACHE", "quality-history/sfxmint_cache.json"))


def _cache_get(cle: str):
    """Cache quotidien des consultations (recherche/roles/sets/sound) pour respecter
    les quotas sans re-interroger l'API pour une même requête du même jour.
    POST (écoute) et téléchargements ne sont jamais cachés."""
    if not CACHE.exists():
        return None
    d = json.loads(CACHE.read_text(encoding="utf-8"))
    if d.get("date") != date.today().isoformat():
        return None
    return d.get(cle)


def _cache_put(cle: str, valeur) -> None:
    d = {"date": date.today().isoformat()}
    if CACHE.exists():
        ancien = json.loads(CACHE.read_text(encoding="utf-8"))
        if ancien.get("date") == d["date"]:
            d.update(ancien)
    d[cle] = valeur
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")


def _key() -> str | None:
    k = os.environ.get("SFXMINT_API_KEY")
    if k:
        return k
    env = Path(".env")
    if env.exists():
        m = re.search(r"SFXMINT_API_KEY\s*=\s*(\S+)", env.read_text(encoding="utf-8"))
        if m:
            return m.group(1)
    return None


def _quotas() -> dict:
    if QUOTAS.exists():
        d = json.loads(QUOTAS.read_text(encoding="utf-8"))
        if d.get("date") == date.today().isoformat():
            return d
    return {"date": date.today().isoformat(), "lookups": 0, "downloads": 0}


def _save_quotas(q: dict) -> None:
    QUOTAS.parent.mkdir(parents=True, exist_ok=True)
    QUOTAS.write_text(json.dumps(q, ensure_ascii=False, indent=1), encoding="utf-8")


def _count(kind: str) -> None:
    q = _quotas()
    q[kind] += 1
    _save_quotas(q)


def _get(path: str, params: dict | None = None, raw: bool = False, timeout: int = 30):
    if params:
        path = f"{path}?{urllib.parse.urlencode(params)}"
    if path.startswith("/api/") and not raw:
        cle = path
        cache = _cache_get(cle)
        if cache is not None:
            return cache
    req = urllib.request.Request(BASE + path, headers={"User-Agent": UA})
    k = _key()
    if k:
        req.add_header("Authorization", f"Bearer {k}")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = r.read()
            if raw:
                return data
            j = json.loads(data)
            if path.startswith("/api/"):
                _count("lookups")
                _cache_put(path, j)
            return j
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        try:
            body = json.loads(body)
        except json.JSONDecodeError:
            pass
        raise SfxmintError(e.code, body) from None


class SfxmintError(Exception):
    """Erreur HTTP de l'API SFXMint (code + corps JSON)."""

    def __init__(self, code: int, body):
        self.code, self.body = code, body
        super().__init__(f"HTTP {code}: {json.dumps(body, ensure_ascii=False)[:400]}")


# ------------------------------------------------------------------ recherche

def search(q: str, limit: int = 3, max_duration_ms: int | None = None,
           loop: bool | None = None, fmt: str | None = None, category: str | None = None) -> dict:
    """Recherche en langage naturel. `response=structured` renvoie candidates/checks/
    closest/library_fit. `library_fit: none` = la bibliothèque n'a pas ce son : le signaler."""
    p = {"q": q, "limit": limit, "response": "structured", "via": "skill"}
    if max_duration_ms is not None:
        p["max_duration_ms"] = max_duration_ms
    if loop is not None:
        p["loop"] = str(loop).lower()
    if fmt:
        p["format"] = fmt
    if category:
        p["category"] = category
    return _get("/api/v1/search", p)


def roles() -> list:
    return _get("/api/v1/roles", {"via": "skill"})


def role(name: str, style: str | None = None) -> dict:
    """Son par défaut d'un rôle (ex. 'button-click', 'notification'). 404 -> rôle inconnu."""
    p = {"via": "skill"}
    if style:
        p["style"] = style
    return _get(f"/api/v1/roles/{urllib.parse.quote(name)}", p)


def sets() -> list:
    return _get("/api/v1/sets", {"via": "skill"})


def sound_set(set_id: str, fmt: str | None = None) -> dict:
    p = {"via": "skill"}
    if fmt:
        p["format"] = fmt
    return _get(f"/api/v1/sets/{urllib.parse.quote(set_id)}", p)


def sound(slug: str) -> dict:
    """Métadonnées complètes d'un son : description, acoustiques, hash par format, licence."""
    return _get(f"/api/v1/sounds/{urllib.parse.quote(slug)}", {"via": "skill"})


# -------------------------------------------------------------------- écoute

def listen_page(title: str, events: list[dict]) -> dict:
    """Crée une page d'écoute pour faire choisir les sons par l'humain.
    events = [{'event': str, 'sounds': [slug, ...], 'recommended': slug?}] (max 40 x 5)."""
    return _post("/api/v1/listen", {"title": title, "events": events})


def picks(code: str) -> dict:
    """Choix faits sur la page d'écoute (nécessite la clé du compte)."""
    return _get(f"/api/v1/listen/{urllib.parse.quote(code)}/picks", {"via": "skill"})


def _post(path: str, payload: dict) -> dict:
    _count("lookups")
    req = urllib.request.Request(BASE + path, method="POST",
                                 data=json.dumps(payload).encode(),
                                 headers={"User-Agent": UA, "Content-Type": "application/json"})
    k = _key()
    if k:
        req.add_header("Authorization", f"Bearer {k}")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise SfxmintError(e.code, json.loads(e.read().decode("utf-8", "replace") or "{}")) from None


# -------------------------------------------------------------- téléchargement

def download(url_or_slug: str, dest_dir: Path | str, fmt: str = "wav") -> dict:
    """Télécharge un son EXACTEMENT depuis une URL renvoyée par l'API (jamais inventée).
    Sans clé -> SfxmintError 429 avec connect_url/user_code/poll_url : transmettre à
    l'humain, ne JAMAIS payer soi-même, ne pas retenter depuis une autre adresse.
    Écrit <slug>.<fmt> + <slug>.meta.json (URL source, licence CC0, sha256)."""
    slug = url_or_slug.rsplit("/", 1)[-1].rsplit(".", 1)[0]
    url = url_or_slug if url_or_slug.startswith("http") else f"{BASE}/dl/{slug}.{fmt}"
    dest = Path(dest_dir)
    dest.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    k = _key()
    if k:
        req.add_header("Authorization", f"Bearer {k}")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            data = r.read()
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        try:
            body = json.loads(body)
        except json.JSONDecodeError:
            pass
        raise SfxmintError(e.code, body) from None
    q = _quotas()
    q["downloads"] += 1
    _save_quotas(q)
    f = dest / f"{slug}.{fmt}"
    f.write_bytes(data)
    meta = {"slug": slug, "fichier": f.name, "url_source": url, "license": "CC0-1.0",
            "sha256": hashlib.sha256(data).hexdigest(), "octets": len(data),
            "provenance": "sfxmint.com — bibliothèque CC0", "key_utilisee": bool(k)}
    try:
        meta.update({kk: sound(slug).get(kk) for kk in ("title", "duration_ms", "acoustics")})
    except SfxmintError:
        pass
    (dest / f"{slug}.meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    return meta


def check_connect(connect_id: str) -> dict:
    """Après que l'humain a connecté son compte (connect_url + user_code) :
    renvoie api_key UNE SEULE fois. À conserver dans .env (SFXMINT_API_KEY)."""
    return _get(f"/api/v1/connect/{urllib.parse.quote(connect_id)}", {"via": "skill"})
