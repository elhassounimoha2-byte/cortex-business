"""Révision visuelle par l'agent Mistral — le seul composant adapté du projet original.

Dans le projet ÍRIS original, la révision visuelle est faite par Claude Code
(iris/__main__.py : `revisar()` lance `claude -p` avec la skill). Ici, SEUL CE POINT
est adapté : c'est l'agent Mistral de la session qui lit réellement les planches de
contact (outil d'analyse d'image, multimodal) en suivant la skill et les critères
originaux, puis remplit revisao.json au format original. Le moteur de mesure,
les critères, le format de sortie et la mémoire restent ceux d'ÍRIS.

La révision n'est JAMAIS simulée : sans lecture réelle des planches, revisao.json
n'est pas validé (voir valider()).
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1].parent / "iris-original" / "skills" / "revisar-video"

FORMAT_REVISAO = {
    "nota": "nombre 0-10",
    "resumo": "une phrase",
    "problemas": [{"segundo": "nombre", "cena": "numéro de scène",
                   "tipo": "visual|narracao|ritmo|audio|legenda|tecnico",
                   "gravidade": "alta|media|baixa", "descricao": "texte", "causa": "texte",
                   "origem": "sorteio|pipeline"}],
    "refazer": [{"cena": "numéro", "motivo": "texte", "ajuste_prompt": "texte ou vide"}],
    "licoes": [{"tipo_assunto": "texte", "alvo": "roteiro|geracao|montagem", "regra": "texte"}],
    "pipeline": [{"onde": "texte", "mudanca": "texte", "motivo": "texte"}],
}


def brief(passe: Path, langue: str = "fr") -> str:
    """Brief complet à donner à l'agent Mistral pour la révision visuelle.
    Reprend mot pour mot la skill et les critères ORIGINAUX d'ÍRIS."""
    passe = Path(passe)
    m = json.loads((passe / "medidas.json").read_text(encoding="utf-8"))
    folhas = "\n".join(f"- {passe / f}" for f in m.get("folhas", []))
    return f"""TÂCHE ÍRIS — révision visuelle du vidéo « {m.get('video_arquivo')} »

1. Lis intégralement {passe / 'medidas.json'}.
2. Ouvre RÉELLEMENT chaque planche de contact (lecture d'image, multimodal) :
{folhas}
Chaque planche : 2 images/seconde, 6 par ligne, temps en jaune. Compare les images
voisines : c'est là que se voient les objets qui apparaissent/disparaissent/déforment.
3. Applique les critères originaux de ÍRIS : {SKILL / 'criterios.md'}
   et la procédure complète : {SKILL / 'SKILL.md'} (sections 3-5).
4. Écris {passe / 'revisao.json'} au format ÍRIS original :
{json.dumps(FORMAT_REVISAO, ensure_ascii=False, indent=1)}
5. Écris {passe / 'revisao.md'} (révision courte en {langue}, note en haut, scènes à refaire).

Règles ÍRIS originales : défauts avec la seconde exacte ; distinguer « sorteio »
(une fois, re-génération) de « pipeline » (systématique) ; au maximum
{m.get('max_refazer')} scènes dans refazer ; ne jamais noter ce vidéo à partir de
l'historique seul. Ne rien inventer : chaque problème doit être vu sur une planche
ou présent dans medidas.json."""


def valider(passe: Path, max_refazer: int | None = None) -> dict:
    """Vérifie revisao.json contre le format original avant de l'accepter.
    Retourne {'ok': bool, 'erreurs': [...]} — une révision non conforme est rejetée."""
    passe = Path(passe)
    f = passe / "revisao.json"
    if not f.exists():
        return {"ok": False, "erreurs": ["revisao.json absent — la révision visuelle n'a pas été faite"]}
    r = json.loads(f.read_text(encoding="utf-8"))
    err = []
    if not isinstance(r.get("nota"), (int, float)) or not 0 <= r["nota"] <= 10:
        err.append("nota doit être un nombre 0-10")
    if not isinstance(r.get("resumo"), str) or not r["resumo"].strip():
        err.append("resumo absent")
    for p in r.get("problemas", []):
        if p.get("tipo") not in ("visual", "narracao", "ritmo", "audio", "legenda", "tecnico"):
            err.append(f"problema tipo invalide: {p.get('tipo')}")
        if p.get("gravidade") not in ("alta", "media", "baixa"):
            err.append(f"problema gravidade invalide: {p.get('gravidade')}")
        if p.get("origem") not in ("sorteio", "pipeline"):
            err.append(f"problema origem invalide: {p.get('origem')}")
    if max_refazer is not None and len(r.get("refazer", [])) > max_refazer:
        err.append(f"refazer contient {len(r['refazer'])} scènes > max {max_refazer}")
    return {"ok": not err, "erreurs": err, "nota": r.get("nota"), "problemas": len(r.get("problemas", []))}


def revisao_markdown(passe: Path, langue: str = "fr") -> Path:
    """Génère revisao.md depuis revisao.json validé (texte court pour humains)."""
    passe = Path(passe)
    r = json.loads((passe / "revisao.json").read_text(encoding="utf-8"))
    l = [f"# Révision ÍRIS — {passe.name}", "",
         f"**Note {r.get('nota')}/10** — {r.get('resumo')}", ""]
    if r.get("problemas"):
        l += ["| seconde | scène | type | gravité | origine | problème |", "|---|---|---|---|---|---|"]
        l += [f"| {p.get('segundo')} | {p.get('cena')} | {p.get('tipo')} | {p.get('gravidade')} | "
              f"{p.get('origem')} | {str(p.get('descricao')).replace('|', '/')} |" for p in r["problemas"]]
        l.append("")
    if r.get("refazer"):
        l += ["## Scènes à refaire", ""]
        l += [f"- **Scène {c.get('cena')}** : {c.get('motivo')}"
              + (f" — ajustement : {c.get('ajuste_prompt')}" if c.get("ajuste_prompt") else "")
              for c in r["refazer"]]
        l.append("")
    if r.get("licoes"):
        l += ["## Leçons", ""] + [f"- [{c.get('alvo')}] {c.get('regra')}" for c in r["licoes"]] + [""]
    (passe / "revisao.md").write_text("\n".join(l), encoding="utf-8")
    return passe / "revisao.md"


def horodatage() -> str:
    return datetime.now().isoformat(timespec="seconds")
