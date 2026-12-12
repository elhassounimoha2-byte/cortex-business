"""Orchestrateur de contrôle qualité Cortex Business — les 8 étapes du cahier des charges.

ÉTAPE 1 génération (hors scope : le générateur existant de l'environnement)
ÉTAPE 2 inspection visuelle  -> moteur ÍRIS ORIGINAL + révision multimodale de l'agent
ÉTAPE 3 sound design         -> VRAIE API SFXMint (recherche, écoute, sélection)
ÉTAPE 4 inspection audio     -> moteur ÍRIS ORIGINAL sur le rendu mixé
ÉTAPE 5 contrôle A/V         -> correspondance événements visuels x sons posés
ÉTAPE 6 correction           -> ne touche QUE les éléments défectueux
ÉTAPE 7 nouvelle inspection  -> re-analyse complète après chaque correction
ÉTAPE 8 validation finale    -> livraison seulement si les contrôles passent

Les projets ÍRIS et SFXMint restent indépendants : l'orchestrateur se contente de
les coordonner via leurs adaptateurs. Chaque étape écrit son état dans etat.json
et ses artefacts dans quality-reports/<video>/.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from . import events as ev_mod
from . import mix, audio_check

RACINE = Path(__file__).resolve().parents[1].parent
RAPPORTS = RACINE / "quality-reports"


class Orchestrateur:
    def __init__(self, video: Path, nom: str | None = None):
        self.video = Path(video)
        self.nom = nom or self.video.stem
        self.dossier = RAPPORTS / self.nom
        self.dossier.mkdir(parents=True, exist_ok=True)
        self.etat_f = self.dossier / "etat.json"
        self.etat = self._charger_etat()

    # --------------------------------------------------------------- état
    def _charger_etat(self) -> dict:
        if self.etat_f.exists():
            return json.loads(self.etat_f.read_text(encoding="utf-8"))
        return {"video": str(self.video), "etapes": {}, "valide": None}

    def _marquer(self, etape: str, statut: str, **detail) -> None:
        self.etat["etapes"][etape] = {"statut": statut, **detail}
        self._sauver()

    def _sauver(self) -> None:
        self.etat_f.write_text(json.dumps(self.etat, ensure_ascii=False, indent=1), encoding="utf-8")

    # --------------------------------------------------- ÉTAPE 2 : inspection
    def inspecter(self, roteiro: Path | None = None) -> dict:
        """ÉTAPE 2 — moteur ÍRIS original. Retourne le brief à donner à l'agent
        Mistral (qui regarde ensuite RÉELLEMENT les planches de contact)."""
        from iris_mistral import inspect as iris_inspect, review as iris_review
        passe = self.dossier / "iris"
        res = iris_inspect.inspecter(self.video, passe, roteiro)
        m = iris_inspect.charger_medidas(res["dossier"])
        brief = iris_review.brief(passe)
        (passe / "brief_agent.md").write_text(brief, encoding="utf-8")
        self._marquer("2_inspection_visuelle", "mesures_ok",
                      medidas=str(res["medidas"]), folhas=[f.name for f in res["folhas"]],
                      note="révision multimodale de l'agent requise (voir brief_agent.md)")
        return {"brief": brief, "medidas": m, "passe": passe}

    def enregistrer_revision(self) -> dict:
        """ÉTAPE 2/8 — valide la revisao.json de l'agent et l'intègre à l'état.
        La révision doit venir d'une lecture réelle des planches (voir review.py)."""
        from iris_mistral import review as iris_review, memory
        passe = self.dossier / "iris"
        m = json.loads((passe / "medidas.json").read_text(encoding="utf-8"))
        v = iris_review.valider(passe, m.get("max_refazer"))
        if not v["ok"]:
            self._marquer("2_inspection_visuelle", "revision_invalide", erreurs=v["erreurs"])
            return v
        iris_review.revisao_markdown(passe)
        r = json.loads((passe / "revisao.json").read_text(encoding="utf-8"))
        self.etat["revisao"] = {"nota": r["nota"], "resumo": r["resumo"],
                                "problemas": len(r.get("problemas", [])),
                                "refazer": r.get("refazer", [])}
        self._marquer("2_inspection_visuelle", "revision_ok", nota=r["nota"])
        memory.memoriser_video(self.nom, r["nota"], r["resumo"], [c.get("cena") for c in r.get("refazer", [])])
        for l in r.get("licoes", []):
            memory.memoriser_lesson(l.get("regra", ""), l.get("tipo_assunto", "geral"), l.get("alvo", "geracao"))
        for p in r.get("problemas", []):
            memory.enregistrer("erreur_visuelle",
                               {"cle": f"{p.get('tipo')}:{str(p.get('descricao'))[:80]}",
                                "seconde": p.get("segundo"), "scene": p.get("cena"),
                                "origine": p.get("origem"), "verifie": "planches ÍRIS"})
        return v

    # -------------------------------------------------- ÉTAPE 3 : sound design
    def sound_design(self, roteiro: Path) -> list[dict]:
        """ÉTAPE 3 — plan sonore depuis la VRAIE bibliothèque SFXMint.
        Retourne la planche à faire écouter/valider (page d'écoute possible)."""
        from sfxmint_mistral import sound_design
        roteiro_data = json.loads(Path(roteiro).read_text(encoding="utf-8"))
        f_medidas = self.dossier / "iris" / "medidas.json"
        mesures = json.loads(f_medidas.read_text(encoding="utf-8")) if f_medidas.exists() else None
        evenements = ev_mod.depuis_roteiro(roteiro_data, mesures)
        plan = sound_design.plan_sonore(evenements)
        violations = sound_design.regles_respectees(plan)
        (self.dossier / "plan_sonore.json").write_text(
            json.dumps({"evenements": evenements, "plan": plan, "violations": violations},
                       ensure_ascii=False, indent=1), encoding="utf-8")
        self._marquer("3_sound_design", "plan_propose", evenements=len(evenements),
                      violations=violations, note="sélection à faire valider (écoute) avant mixage")
        return plan

    def page_ecoute(self) -> str:
        """Crée la page d'écoute SFXMint réelle pour que l'humain choisisse les sons."""
        from sfxmint_mistral import client
        donnees = json.loads((self.dossier / "plan_sonore.json").read_text(encoding="utf-8"))
        evs = []
        for p in donnees["plan"]:
            if p.get("slug"):
                sons = [p["slug"]] + p.get("alternatives", [])[:2]
                evs.append({"event": f"{p['type']}_{p['t_s']}s", "sounds": sons, "recommended": p["slug"]})
        if not evs:
            raise RuntimeError("aucun son proposé : rien à faire écouter")
        page = client.listen_page(f"Sound design — {self.nom}", evs)
        self._marquer("3_sound_design", "page_ecoute", url=page.get("listen_url"))
        return page.get("listen_url", "")

    # -------------------------------------------- ÉTAPES 4-6 : mix, contrôles
    def mixer(self, roteiro: Path, fichiers: dict[str, Path], sortie: Path | None = None) -> dict:
        """Pose les sons (validés) et enchaîne étape 4 (audio) + étape 5 (A/V)."""
        donnees = json.loads((self.dossier / "plan_sonore.json").read_text(encoding="utf-8"))
        plan = [p for p in donnees["plan"] if p.get("slug")]
        for p in plan:
            p["type_evenement"] = p["type"]
        if sortie is None:
            sortie = self.dossier / f"{self.nom}-avec-sfx.mp4"
        mixe = mix.mixer(self.video, plan, fichiers, sortie)
        poses = mixe["poses"]
        for p, cue in zip(poses, plan):
            p["type_evenement"] = cue.get("type")
            f = fichiers.get(cue.get("slug"))
            p["duree_s"] = round(mix.duree_fichier(f), 3) if f else (cue.get("duree_ms") or 0) / 1000
        etape4 = audio_check.inspecter_audio(sortie, self.dossier / "iris-mix")
        etape5 = audio_check.controler_plan(plan, donnees["evenements"], poses)
        self.etat["mix"] = {"sortie": str(sortie), "poses": poses,
                            "mesures": mixe["mesures_mix"]}
        self.etat["etape4_audio"] = etape4
        self.etat["etape5_av"] = etape5
        self._sauver()
        return {"mix": mixe, "etape4": etape4, "etape5": etape5}

    # ------------------------------------------ ÉTAPES 6-7 : correction, re-inspection
    def corriger_et_reinspecter(self, corrections: list[str], roteiro: Path | None = None) -> dict:
        """ÉTAPE 6+7 — applique les corrections listées (fichiers corrigés fournis par
        l'agent), puis relance l'inspection COMPLÈTE. On ne touche pas au reste."""
        for c in corrections:
            from iris_mistral import memory
            memory.enregistrer("correction", {"description": c, "video": self.nom,
                                              "verifie": "inspection ÍRIS à suivre (étape 7)"})
        res = self.inspecter(roteiro)
        self._marquer("7_nouvelle_inspection", "faite",
                      note="comparer avec la révision précédente : seuls les défauts corrigés doivent avoir disparu")
        return res

    # ------------------------------------------------- ÉTAPE 8 : validation
    def valider(self) -> dict:
        """ÉTAPE 8 — la vidéo n'est déclarée validée que si les contrôles passent."""
        e = self.etat
        blocages = []
        if e["etapes"].get("2_inspection_visuelle", {}).get("statut") != "revision_ok":
            blocages.append("révision visuelle ÍRIS non validée")
        a5 = e.get("etape5_av", {})
        if a5 and not a5.get("ok"):
            blocages += [f"A/V : {x}" for x in a5.get("erreurs", [])]
        a4 = e.get("etape4_audio", {}).get("constats", {})
        if a4.get("saturation"):
            blocages.append(f"saturation audio : {a4['saturation']} passages au teto")
        mm = e.get("mix", {}).get("mesures", {})
        if mm and not mm.get("sans_saturation", True):
            blocages.append(f"pic mix à {mm.get('pic_dbfs')} dBFS")
        self.etat["valide"] = not blocages
        self.etat["blocages"] = blocages
        self._sauver()
        rapport = ["# Validation finale — " + self.nom, "",
                   f"**Verdict : {'VALIDÉE' if self.etat['valide'] else 'NON VALIDÉE'}**", ""]
        if blocages:
            rapport += ["## Blocages", ""] + [f"- {b}" for b in blocages] + [""]
        if e.get("revisao"):
            rapport += [f"Révision ÍRIS : note {e['revisao']['nota']}/10 — {e['revisao']['resumo']}", ""]
        if e.get("mix"):
            rapport += [f"Mix : {len(e['mix']['poses'])} sons posés, "
                        f"LUFS {e['mix']['mesures'].get('lufs_integre')}, "
                        f"pic {e['mix']['mesures'].get('pic_dbfs')} dBFS", ""]
        f = self.dossier / "validation_finale.md"
        f.write_text("\n".join(rapport), encoding="utf-8")
        return {"valide": self.etat["valide"], "blocages": blocages, "rapport": str(f)}
