# Skill Sheet

An RPG-style character sheet for learning a field properly. It shows:

- **A radar** of your average level in each branch, with a dashed ring at "PhD-ready" (level 3)
- **A quest log** of the spaced-repetition reviews due today
- **A skill tree** where untested skills stay in the fog and frontier topics stay locked
- **A battle log** of every exercise you got right or wrong
- **A bestiary** of the misconceptions you've uncovered

There is nothing to install and no server. `index.html` reads `state.json`, and `skills.py` updates it using only the Python standard library.

## Rules

| Level | Meaning |
|---|---|
| ? | Not assessed yet (in the fog) |
| 0 | Unknown |
| 1 | Recall: you can state it |
| 2 | Compute: you can do standard problems |
| 3 | Derive: you can prove and rebuild it (PhD-ready) |
| 4 | Master: you can apply it to new problems, critique papers that use it, and teach it |

Spaced repetition uses Leitner boxes. A skill in box 1, 2, 3, 4 or 5 comes back after 1, 3, 7, 16 or 35 days. A hit moves it up one box; a miss sends it back to box 1.

## Setup

1. Put these files in a new GitHub repository.
2. Create your own sheet:
   ```bash
   python skills.py init --name "Your Name" --force
   ```
   Or copy `state.example.json` to `state.json`.
3. Optional: turn on **Settings → Pages → Deploy from branch → main / root** to view the sheet at `https://<user>.github.io/<repo>/`. If the repo is public, anyone with the URL can see your progress.

To view it locally, run `python -m http.server` in this folder and open http://localhost:8000. Opening `index.html` directly also works, but the page will ask you to pick `state.json` by hand.

## Daily use

```bash
python skills.py due                          # what to review today
python skills.py rate calc_int 1 --note "integration by parts ok"
python skills.py review calc1 hit             # passed a review
python skills.py review series miss --misconception --note "thought Σ1/n converges"
python skills.py log "Gamma integral" miss --note "forgot n!"
python skills.py session                      # count a study session
python skills.py status                       # text radar in the terminal
python skills.py list --branch Math           # skill ids
git commit -am "session" && git push          # the Pages site updates
```

## Using it with an AI tutor

Paste `state.json` into the chat at the start of a session, and ask for the reviews that are due plus new exercises on your weakest branch. At the end, ask for the `skills.py` commands that record the session, or for the updated `state.json`.

## Customizing

The skill tree lives in `DEFAULT_SKILLS` at the top of `skills.py`, as `(id, name, branch, tier, locked)`. The branches are listed in `BRANCHES` there and in `BR` in `index.html`. If you rename a branch, change it in both places.

MIT licensed.
