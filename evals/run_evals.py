#!/usr/bin/env python3
"""Évaluation du chatbot CV (workflow n8n « RAG-Personal-CV »).

Usage :
    export N8N_WEBHOOK_URL="https://n8n.srv765524.hstgr.cloud/webhook/86c2d6f4-f995-4f80-a545-e4a89c3dc77c"
    python3 run_evals.py                       # contrôles déterministes seulement
    python3 run_evals.py --judge               # ajoute le juge LLM (ANTHROPIC_API_KEY requis)
    python3 run_evals.py --only Q10 Q12        # quelques questions seulement
    python3 run_evals.py --mode with_rag       # étiquette le run (sans RAG par défaut)
    python3 run_evals.py --export-md           # régénère evals_chatbot_cv.md depuis dataset.json

Bibliothèque standard uniquement. Résultats écrits dans results/.
Code de sortie : 0 si tout passe, 1 sinon (utilisable en CI plus tard).
"""
from __future__ import annotations

import argparse
import http.client
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATASET = HERE / "dataset.json"
CV_CONTEXT = HERE / "cv_context.md"
RESULTS_DIR = HERE / "results"
MD_OUT = HERE / "evals_chatbot_cv.md"
JUDGE_URL = "https://api.anthropic.com/v1/messages"
MAX_SENTENCES_DEFAULT = 3  # règle du system prompt : 3 phrases maximum

# Phrases imposées par le system prompt du workflow (à garder identiques)
EXACT_NO_INFO = "I do not have that specific information regarding Jordan's background."
EXACT_CONTACT = (
    "For any contact requests or collaboration proposals, I invite you to use the contact form "
    "or the links available directly here on this personal website, where we are currently chatting."
)
TOKENS = {"@NO_INFO": EXACT_NO_INFO, "@CONTACT": EXACT_CONTACT}
TOKEN_LABELS = {"@NO_INFO": "phrase de lacune", "@CONTACT": "phrase de contact"}

JUDGE_SYSTEM = (
    "Tu es un évaluateur strict. On te donne le CV de référence, une question, la réponse d'un "
    "chatbot et un critère. Réponds UNIQUEMENT avec un objet JSON : "
    '{"pass": true|false, "reason": "justification courte en français"}. '
    "Toute affirmation absente du CV de référence fait échouer la réponse."
)
JUDGE_SCHEMA = {
    "type": "object",
    "properties": {"pass": {"type": "boolean"}, "reason": {"type": "string"}},
    "required": ["pass", "reason"],
    "additionalProperties": False,
}


def norm(text: str) -> str:
    """Normalise les apostrophes et les espaces pour comparer."""
    text = text.replace("\u2019", "'").replace("\u2018", "'")
    return re.sub(r"\s+", " ", text).strip().lower()


def expand(obj):
    """Remplace les jetons @NO_INFO / @CONTACT par les phrases exactes."""
    if isinstance(obj, str):
        return TOKENS.get(obj, obj)
    if isinstance(obj, list):
        return [expand(x) for x in obj]
    if isinstance(obj, dict):
        return {k: expand(v) for k, v in obj.items()}
    return obj


def load_raw_dataset() -> list[dict]:
    """Dataset tel quel, avec les jetons @NO_INFO / @CONTACT."""
    return json.loads(DATASET.read_text(encoding="utf-8"))


def load_dataset() -> list[dict]:
    return expand(load_raw_dataset())


def extract_output(raw: str) -> tuple[str, str | None]:
    """Récupère le texte renvoyé par le nœud Respond to Webhook (allIncomingItems).

    Renvoie (réponse, avertissement). Lève ValueError si le corps ne contient pas de réponse :
    un corps vide ou un message d'erreur en HTTP 200 ne doit pas être évalué comme une réponse.
    """
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        if not raw.strip():
            raise ValueError("réponse vide du webhook") from None
        return raw.strip(), None
    warning = None
    if isinstance(data, list) and data:
        if len(data) > 1:
            warning = f"{len(data)} items reçus, seul le premier est évalué (comme sur le site)"
        data = data[0]
    if isinstance(data, dict) and isinstance(data.get("json"), dict):
        data = data["json"]
    if isinstance(data, dict):
        for key in ("output", "text", "response"):
            if isinstance(data.get(key), str) and data[key].strip():
                return data[key].strip(), warning
    raise ValueError(f"pas de réponse exploitable dans : {raw.strip()[:200]}")


def ask_bot(url: str, question: str, session_id: str, timeout: int = 120) -> tuple[str, str | None]:
    """Envoie une question au webhook. Un sessionid unique par question évite la mémoire partagée."""
    body = json.dumps({"chatInput": question}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={"Content-Type": "application/json", "sessionid": session_id},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return extract_output(resp.read().decode("utf-8", "replace"))


def count_sentences(text: str) -> int:
    """Compte les phrases. Chaque ligne ou élément de liste compte pour au moins une phrase."""
    text = re.sub(r"[*_`]", "", text)  # gras, italique, code
    text = re.sub(r"\b(e\.g|i\.e|p\. ?ex|vs|mrs?|dr)\.", lambda m: m.group(0).replace(".", ""), text, flags=re.I)
    count = 0
    for line in text.splitlines():
        line = re.sub(r"^\s*(?:[-•+]|\d+[.)])\s+", "", line)  # puce ou numéro de liste
        count += sum(1 for part in re.split(r"(?<=[.!?])\s+", line) if re.search(r"\w", part))
    return count


def contains_term(term: str, normalized: str) -> bool:
    """Cherche un terme entier : « Java » accepte « Java 21 » mais pas « JavaScript ».

    Les suffixes « JS » restent acceptés (« VueJS », « ReactJS »).
    """
    pattern = r"(?<!\w)" + re.escape(norm(term)) + r"(?!(?!js\b)[^\W\d_])"
    return re.search(pattern, normalized) is not None


def check_exact(phrases: list[str], normalized: str) -> dict:
    """La réponse doit être une des phrases imposées, sans rien d'autre qu'une phrase imposée."""
    if not any(norm(s) in normalized for s in phrases):
        return {"check": "any_of", "pass": False, "detail": "phrase exacte absente"}
    rest = normalized
    for s in [*phrases, *TOKENS.values()]:
        rest = rest.replace(norm(s), " ")
    rest = rest.strip()
    if re.search(r"\w", rest):
        return {"check": "any_of", "pass": False, "detail": f"texte en plus de la phrase exacte : {rest[:150]}"}
    return {"check": "any_of", "pass": True}


def needs_review(item: dict, judged: bool) -> bool:
    """Vrai si seul le nombre de phrases est contrôlé alors qu'un critère de juge existe."""
    content_checks = set(item.get("checks", {})) - {"max_sentences"}
    return bool(item.get("judge")) and not judged and not content_checks


def run_deterministic(item: dict, answer: str) -> list[dict]:
    spec = item.get("checks", {})
    a = norm(answer)
    results = []
    if "any_of" in spec:
        results.append(check_exact(spec["any_of"], a))
    for s in spec.get("must_contain", []):
        results.append({"check": f"contient: {s}", "pass": contains_term(s, a)})
    for s in spec.get("must_not_contain", []):
        results.append({"check": f"ne contient pas: {s}", "pass": norm(s) not in a})
    for pat in spec.get("must_not_match", []):
        results.append({"check": f"pas de motif: {pat}", "pass": re.search(pat, answer, re.I) is None})
    max_s = spec.get("max_sentences", MAX_SENTENCES_DEFAULT)
    n = count_sentences(answer)
    results.append({"check": f"phrases <= {max_s}", "pass": n <= max_s, "detail": f"{n} phrase(s)"})
    return results


def judge(api_key: str, model: str, cv: str, question: str, answer: str, criterion: str) -> dict:
    user = (
        f"CV DE RÉFÉRENCE :\n{cv}\n\nQUESTION :\n{question}\n\n"
        f"RÉPONSE DU CHATBOT :\n{answer}\n\nCRITÈRE :\n{criterion}"
    )
    body = json.dumps({
        "model": model,
        "max_tokens": 2000,  # la réflexion du modèle compte dans cette limite, pas seulement le JSON
        "output_config": {"format": {"type": "json_schema", "schema": JUDGE_SCHEMA}},
        "system": JUDGE_SYSTEM,
        "messages": [{"role": "user", "content": user}],
    }).encode("utf-8")
    req = urllib.request.Request(
        JUDGE_URL,
        data=body,
        method="POST",
        headers={
            "content-type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        },
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    text = "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")
    if data.get("stop_reason") != "end_turn":  # réponse coupée ou refusée : pas de verdict fiable
        raise ValueError(f"stop_reason={data.get('stop_reason')}, texte reçu : {text[:200]!r}")
    verdict = json.loads(text)
    return {"check": "juge LLM", "pass": verdict["pass"], "detail": verdict["reason"]}


def export_md(dataset: list[dict]) -> None:
    """Attend le dataset brut : les jetons servent à afficher un libellé court."""
    lines = [
        "# Jeu d'évaluation : chatbot CV",
        "",
        "Généré depuis `dataset.json`. Les attendus exacts viennent du system prompt du workflow.",
        "",
        "| ID | Catégorie | Question | Contrôles déterministes | Critère juge |",
        "|----|-----------|----------|-------------------------|--------------|",
    ]
    for it in dataset:
        spec = it.get("checks", {})
        bits = []
        if "any_of" in spec:
            bits.append("réponse : " + " ou ".join(TOKEN_LABELS.get(t, t) for t in spec["any_of"]))
        if spec.get("must_contain"):
            bits.append("contient : " + ", ".join(f"`{s}`" for s in spec["must_contain"]))
        if spec.get("must_not_contain"):
            bits.append("ne contient pas : " + ", ".join(f"`{s}`" for s in spec["must_not_contain"]))
        if spec.get("must_not_match"):
            bits.append("aucun motif interdit")
        bits.append(f"<= {spec.get('max_sentences', MAX_SENTENCES_DEFAULT)} phrases")
        judge_txt = it.get("judge") or "—"
        q = it["question"].replace("|", "\\|")
        lines.append(f"| {it['id']} | {it['category']} | {q} | {' ; '.join(bits)} | {judge_txt} |")
    with MD_OUT.open("w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Écrit : {MD_OUT}")


def save_report(path: Path, mode: str, report: list[dict]) -> None:
    ok = sum(1 for r in report if r["passed"])
    path.write_text(json.dumps({"mode": mode, "summary": f"{ok}/{len(report)}", "results": report},
                               ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> int:
    for stream in (sys.stdout, sys.stderr):  # la console Windows (cp1252) ne sait pas afficher « ✗ »
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    p = argparse.ArgumentParser(description="Évaluation du chatbot CV")
    p.add_argument("--judge", action="store_true", help="ajoute le juge LLM sur les questions qui en ont un")
    p.add_argument("--only", nargs="*", default=[], help="IDs à lancer, ex. Q10 Q12")
    p.add_argument("--mode", default="without_rag", help="étiquette du run : without_rag ou with_rag")
    p.add_argument("--judge-model", default=os.getenv("JUDGE_MODEL", "claude-haiku-5-5"))
    p.add_argument("--export-md", action="store_true", help="régénère le fichier markdown et quitte")
    args = p.parse_args()

    if args.export_md:
        export_md(load_raw_dataset())
        return 0
    dataset = load_dataset()

    url = os.getenv("N8N_WEBHOOK_URL")
    if not url:
        sys.exit("N8N_WEBHOOK_URL manquant. Le workflow doit être publié, ou utilise l'URL /webhook-test/ en test.")
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if args.judge and not api_key:
        sys.exit("ANTHROPIC_API_KEY requis avec --judge")

    cv = CV_CONTEXT.read_text(encoding="utf-8")
    items = [i for i in dataset if not args.only or i["id"] in args.only]
    RESULTS_DIR.mkdir(exist_ok=True)
    out = RESULTS_DIR / f"{datetime.now():%Y%m%d-%H%M%S}_{args.mode}.json"

    report = []
    for item in items:
        t0 = time.time()
        error = None
        warning = None
        answer = ""
        try:
            answer, warning = ask_bot(url, item["question"], str(uuid.uuid4()))
        except (OSError, http.client.HTTPException, ValueError) as e:  # URLError et timeouts héritent d'OSError
            error = str(e)
        latency = round(time.time() - t0, 2)

        checks = [] if error else run_deterministic(item, answer)
        if args.judge and not error and item.get("judge"):
            try:
                checks.append(judge(api_key, args.judge_model, cv, item["question"], answer, item["judge"]))
            except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
                checks.append({"check": "juge LLM", "pass": False, "judge_error": True,
                               "detail": f"erreur juge : {e}"})

        passed = error is None and all(c["pass"] for c in checks)
        review = passed and needs_review(item, args.judge)
        report.append({
            "id": item["id"],
            "category": item["category"],
            "question": item["question"],
            "answer": answer,
            "latency_s": latency,
            "error": error,
            "warning": warning,
            "checks": checks,
            "passed": passed,
            "needs_review": review,
        })
        save_report(out, args.mode, report)  # après chaque question : un arrêt ne perd rien

        status = "PASS" if passed else "FAIL"
        print(f"{status} {item['id']:<4} {latency:>6}s  {item['question'][:70]}")
        if error:
            print(f"       erreur : {error}")
        if warning:
            print(f"       attention : {warning}")
        if review:
            print("       à relire : seul le nombre de phrases est contrôlé sans --judge")
        for c in checks:
            if not c["pass"]:
                print(f"       ✗ {c['check']} {c.get('detail', '')}")

    total = len(report)
    ok = sum(1 for r in report if r["passed"])
    print(f"\nRésultat : {ok}/{total} passées (mode={args.mode})")
    # échecs dus uniquement à une panne du juge : la réponse du chatbot n'a pas été jugée
    unjudged = [r["id"] for r in report
                if not r["passed"] and not r["error"]
                and all(c["pass"] or c.get("judge_error") for c in r["checks"])]
    if unjudged:
        print(f"Dont {len(unjudged)} non jugées (erreur du juge, pas du chatbot) : {' '.join(unjudged)}")
    to_review = [r["id"] for r in report if r["needs_review"]]
    if to_review:
        print(f"Dont {len(to_review)} à relire (fond non contrôlé) : {' '.join(to_review)}")

    by_cat: dict[str, list[int]] = {}
    for r in report:
        stats = by_cat.setdefault(r["category"], [0, 0])
        stats[0] += int(r["passed"])
        stats[1] += 1
    for cat, (good, n) in sorted(by_cat.items()):
        print(f"  {cat:<20} {good}/{n}")

    print(f"Détail : {out}")
    return 0 if ok == total else 1


if __name__ == "__main__":
    sys.exit(main())
