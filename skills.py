#!/usr/bin/env python3
"""Skill Sheet CLI: an RPG-style tracker for learning with spaced repetition.

Everything lives in state.json, which index.html reads and draws.
Only the Python standard library is needed.

Examples
    python skills.py init --name "Ada"          # fresh sheet, every skill in the fog
    python skills.py rate calc1 2 --note "chain rule ok"
    python skills.py review calc1 hit           # Leitner: move up a box
    python skills.py review series miss --misconception --note "thought sum 1/n converges"
    python skills.py log "Gamma integral" miss --note "skipped"
    python skills.py due                        # what to review today
    python skills.py status                     # text radar
    python skills.py session                    # count a study session
    python skills.py list [--branch Math]
"""
import argparse
import datetime as dt
import json
import sys
from pathlib import Path

STATE = Path(__file__).with_name("state.json")
INTERVALS = {1: 1, 2: 3, 3: 7, 4: 16, 5: 35}  # box -> days until next review
BRANCHES = ["Math", "Prob & Stats", "Econometrics", "Causal Inference",
            "Micro & Structural", "ML / DL / AI", "Coding", "Frontier"]

# (id, name, branch, tier, locked)
DEFAULT_SKILLS = [
    ("calc1", "Calculus 1: limits, derivatives, chain rule", "Math", 0, False),
    ("calc_int", "Integration techniques", "Math", 0, False),
    ("series", "Series & Taylor expansions", "Math", 0, False),
    ("multivar", "Multivariable calculus: gradients, Hessians, Jacobians", "Math", 0, False),
    ("multint", "Multiple integrals & change of variables", "Math", 0, False),
    ("linalg", "Linear algebra: rank, inverses, projections", "Math", 0, False),
    ("eig", "Eigendecomposition, SVD, definiteness", "Math", 0, False),
    ("matcalc", "Matrix calculus", "Math", 0, False),
    ("analysis", "Real analysis: sequences, continuity, compactness", "Math", 1, False),
    ("optim", "Constrained optimization: Lagrange, KKT, envelope", "Math", 1, False),
    ("dp", "Fixed points & dynamic programming", "Math", 1, False),
    ("prob", "Probability basics: Bayes, independence, counting", "Prob & Stats", 0, False),
    ("dist", "Distributions & transformations of random variables", "Prob & Stats", 0, False),
    ("condexp", "Conditional expectation & iterated expectations", "Prob & Stats", 0, False),
    ("asym", "Asymptotics: LLN, CLT, Slutsky, delta method", "Prob & Stats", 1, False),
    ("estim", "Estimation theory: MLE, sufficiency, Cramér–Rao", "Prob & Stats", 1, False),
    ("testing", "Hypothesis testing: Wald, LR, LM, power", "Prob & Stats", 1, False),
    ("boot", "Bootstrap & resampling", "Prob & Stats", 1, False),
    ("olsmat", "OLS in matrix form, FWL theorem", "Econometrics", 1, False),
    ("olsasy", "OLS asymptotics", "Econometrics", 1, False),
    ("se", "Robust & clustered standard errors", "Econometrics", 1, False),
    ("iv", "IV / 2SLS, weak instruments", "Econometrics", 1, False),
    ("gmm", "GMM & extremum estimators", "Econometrics", 1, False),
    ("mle_dc", "MLE & discrete choice: logit, probit", "Econometrics", 1, False),
    ("panel", "Panel data: FE, RE, dynamic panels", "Econometrics", 1, False),
    ("nonpar", "Nonparametrics: kernels, sieves", "Econometrics", 1, False),
    ("po", "Potential outcomes & identification", "Causal Inference", 1, False),
    ("rct", "Randomized experiments & inference", "Causal Inference", 1, False),
    ("selobs", "Selection on observables: matching, IPW, doubly robust", "Causal Inference", 1, False),
    ("late", "IV as LATE: compliers, monotonicity", "Causal Inference", 1, False),
    ("did", "Classic difference-in-differences", "Causal Inference", 1, False),
    ("rdd", "Regression discontinuity", "Causal Inference", 1, False),
    ("synth", "Synthetic control", "Causal Inference", 1, False),
    ("consumer", "Consumer & producer theory, duality", "Micro & Structural", 1, False),
    ("ge", "General equilibrium & welfare theorems", "Micro & Structural", 1, False),
    ("games", "Game theory: Nash, SPE, Bayesian games", "Micro & Structural", 1, False),
    ("info", "Information economics & mechanism design", "Micro & Structural", 1, False),
    ("growth", "Growth: Solow, Ramsey, endogenous growth", "Micro & Structural", 1, False),
    ("struct_static", "Structural demand estimation: BLP-style", "Micro & Structural", 2, False),
    ("struct_dyn", "Dynamic structural models: Rust-style", "Micro & Structural", 2, False),
    ("sl", "Statistical learning: bias–variance, CV", "ML / DL / AI", 2, False),
    ("reg", "Regularization: ridge, lasso, elastic net", "ML / DL / AI", 2, False),
    ("trees", "Trees, random forests, boosting", "ML / DL / AI", 2, False),
    ("lt", "Learning theory basics", "ML / DL / AI", 2, False),
    ("nn", "Neural nets & backprop by hand", "ML / DL / AI", 2, False),
    ("opt_dl", "Optimization for deep learning: SGD, Adam", "ML / DL / AI", 2, False),
    ("arch", "CNNs & RNNs", "ML / DL / AI", 2, False),
    ("transf", "Attention & transformers", "ML / DL / AI", 2, False),
    ("gen", "Generative models: VAE, diffusion, LLMs", "ML / DL / AI", 2, False),
    ("rl", "Reinforcement learning basics", "ML / DL / AI", 2, False),
    ("py", "Python: NumPy, pandas, statsmodels", "Coding", 0, False),
    ("r", "R: tidyverse, fixest", "Coding", 0, False),
    ("stata", "Stata: reghdfe, do-file workflow", "Coding", 0, False),
    ("sim", "Monte Carlo simulation", "Coding", 1, False),
    ("estcode", "Coding estimators from scratch", "Coding", 1, False),
    ("torch", "PyTorch", "Coding", 2, False),
    ("repro", "Reproducibility: git, project structure", "Coding", 1, False),
    ("dml", "Double/debiased machine learning", "Frontier", 3, True),
    ("hte", "Heterogeneous effects & causal forests", "Frontier", 3, True),
    ("stagdid", "Staggered DiD & new estimators", "Frontier", 3, True),
    ("sdid", "Synthetic DiD", "Frontier", 3, True),
    ("shiftshare", "Shift-share designs", "Frontier", 3, True),
    ("designinf", "Design-based inference", "Frontier", 3, True),
    ("partialid", "Partial identification", "Frontier", 3, True),
    ("eb", "Empirical Bayes & shrinkage", "Frontier", 3, True),
    ("conformal", "Conformal prediction", "Frontier", 3, True),
    ("llm_econ", "LLMs & text as data in economics", "Frontier", 3, True),
    ("adaptive", "Adaptive experiments & bandits", "Frontier", 3, True),
    ("mlstruct", "ML for structural estimation", "Frontier", 3, True),
]


def today():
    return dt.date.today().isoformat()


def plus_days(n):
    return (dt.date.today() + dt.timedelta(days=n)).isoformat()


def load():
    if not STATE.exists():
        sys.exit("No state.json yet. Run: python skills.py init")
    return json.loads(STATE.read_text(encoding="utf-8"))


def save(s):
    STATE.write_text(json.dumps(s, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def find(s, sid):
    for k in s["skills"]:
        if k["id"] == sid:
            return k
    ids = ", ".join(k["id"] for k in s["skills"])
    sys.exit(f"Unknown skill '{sid}'. Known ids: {ids}")


def add_log(s, topic, ok, note="", misconception=False):
    e = {"d": today(), "topic": topic, "ok": ok, "note": note}
    if misconception:
        e["kind"] = "miss"
    s.setdefault("log", []).append(e)


def cmd_init(a):
    if STATE.exists() and not a.force:
        sys.exit("state.json already exists. Use --force to overwrite it.")
    skills = []
    for sid, n, b, t, locked in DEFAULT_SKILLS:
        k = {"id": sid, "n": n, "b": b, "t": t, "lv": None}
        if locked:
            k["locked"] = True
        skills.append(k)
    save({"profile": {"name": a.name, "started": today(), "sessions": 0},
          "skills": skills, "log": []})
    print(f"Created state.json for {a.name} with {len(skills)} skills.")


def cmd_rate(a):
    s = load()
    k = find(s, a.id)
    if not 0 <= a.level <= 4:
        sys.exit("Level must be 0-4.")
    k["lv"] = a.level
    k.pop("locked", None)
    k.setdefault("box", 1)
    k["last"] = today()
    k["next"] = plus_days(INTERVALS[k["box"]])
    if a.note:
        k["note"] = a.note
    save(s)
    print(f"{k['n']}: level {a.level}, box {k['box']}, next review {k['next']}")


def cmd_review(a):
    s = load()
    k = find(s, a.id)
    hit = a.result == "hit"
    box = k.get("box") or 1
    box = min(box + 1, 5) if hit else 1
    k["box"] = box
    k["last"] = today()
    k["next"] = plus_days(INTERVALS[box])
    if k.get("lv") is None:
        k["lv"] = 0
    if a.level is not None:
        k["lv"] = a.level
    if a.note:
        k["note"] = a.note
    add_log(s, a.topic or k["n"], hit, a.note or "", a.misconception)
    save(s)
    print(f"{'Hit' if hit else 'Miss'}: {k['n']} -> box {box}, next {k['next']}")


def cmd_log(a):
    s = load()
    add_log(s, a.topic, a.result == "hit", a.note or "", a.misconception)
    save(s)
    print("Logged.")


def cmd_session(a):
    s = load()
    s["profile"]["sessions"] = s["profile"].get("sessions", 0) + 1
    save(s)
    print(f"Session {s['profile']['sessions']} counted.")


def cmd_due(a):
    s = load()
    t = today()
    due = sorted((k for k in s["skills"] if k.get("next") and k["next"] <= t), key=lambda k: k["next"])
    if not due:
        print("Nothing due today.")
    for k in due:
        tag = "OVERDUE" if k["next"] < t else "today"
        print(f"[{tag:7}] {k['id']:14} lv {k.get('lv')}  box {k.get('box')}  {k['n']}")


def cmd_status(a):
    s = load()
    print(f"{s['profile'].get('name', '')}  ·  sessions {s['profile'].get('sessions', 0)}")
    for b in BRANCHES:
        ks = [k for k in s["skills"] if k["b"] == b]
        if not ks:
            continue
        assessed = [k for k in ks if k.get("lv") is not None]
        avg = sum((k.get("lv") or 0) for k in ks) / len(ks)
        bar = "#" * round(avg * 5) + "." * (20 - round(avg * 5))
        label = f"{avg:.1f}" if assessed else " ? "
        print(f"{b:20} {bar} {label} / 4  ({len(assessed)}/{len(ks)} assessed)")


def cmd_list(a):
    s = load()
    for k in s["skills"]:
        if a.branch and k["b"] != a.branch:
            continue
        lv = "?" if k.get("lv") is None else k["lv"]
        print(f"{k['id']:14} T{k['t']} lv {lv}  {k['n']}")


def main():
    p = argparse.ArgumentParser(description="RPG-style skill sheet with spaced repetition")
    sp = p.add_subparsers(dest="cmd", required=True)

    q = sp.add_parser("init", help="create a fresh state.json")
    q.add_argument("--name", default="The Economist")
    q.add_argument("--force", action="store_true")
    q.set_defaults(f=cmd_init)

    q = sp.add_parser("rate", help="set a skill's level 0-4 (reveals it from the fog)")
    q.add_argument("id"); q.add_argument("level", type=int); q.add_argument("--note")
    q.set_defaults(f=cmd_rate)

    q = sp.add_parser("review", help="record a spaced-repetition review")
    q.add_argument("id"); q.add_argument("result", choices=["hit", "miss"])
    q.add_argument("--level", type=int, help="optionally change the level too")
    q.add_argument("--topic", help="log entry title (defaults to the skill name)")
    q.add_argument("--note"); q.add_argument("--misconception", action="store_true")
    q.set_defaults(f=cmd_review)

    q = sp.add_parser("log", help="add a battle-log entry without touching a skill")
    q.add_argument("topic"); q.add_argument("result", choices=["hit", "miss"])
    q.add_argument("--note"); q.add_argument("--misconception", action="store_true")
    q.set_defaults(f=cmd_log)

    sp.add_parser("session", help="count one study session").set_defaults(f=cmd_session)
    sp.add_parser("due", help="list reviews due today").set_defaults(f=cmd_due)
    sp.add_parser("status", help="text radar per branch").set_defaults(f=cmd_status)
    q = sp.add_parser("list", help="list skills and ids"); q.add_argument("--branch")
    q.set_defaults(f=cmd_list)

    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
