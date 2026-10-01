"""
tasks.py - deterministic task generator.

Produces tasks.jsonl: 6 domains x topics x constraint-combinations, each task carrying
three independent verifiable constraints plus one interruption of each type
(additive / revision / retraction).

Determinism: everything derives from a single integer seed. Re-running with the same seed
reproduces tasks.jsonl byte for byte.
"""
import argparse
import json
import random

from .verifiers import AXIS, describe

WORDS_PER_ITEM = 12

# ----------------------------------------------------------------- domain content

DOMAINS = {
    "travel": [
        ("a packing list for a beach trip", ["sunscreen", "towel", "sandals"]),
        ("things to do before an international flight", ["passport", "currency", "charger"]),
        ("a carry-on checklist for a business trip", ["laptop", "charger", "documents"]),
        ("tips for travelling with a toddler", ["snacks", "stroller", "wipes"]),
        ("what to pack for a winter hiking trip", ["gloves", "thermos", "boots"]),
        ("ways to save money on a city break", ["hostel", "transit", "museums"]),
        ("a checklist before a long road trip", ["tyres", "coolant", "playlist"]),
        ("things to check when booking a hotel", ["refund", "location", "reviews"]),
        ("a beginner camping equipment list", ["tent", "lantern", "sleeping"]),
        ("how to prepare for a first solo trip", ["itinerary", "insurance", "copies"]),
    ],
    "study": [
        ("study tips for final exams", ["sleep", "notes", "practice"]),
        ("ways to stay focused while revising", ["timer", "phone", "breaks"]),
        ("how to take better lecture notes", ["shorthand", "diagrams", "review"]),
        ("steps to prepare for an oral presentation", ["rehearse", "timing", "cards"]),
        ("ways to remember vocabulary in a new language", ["flashcards", "context", "repetition"]),
        ("how to plan a semester-long project", ["milestones", "calendar", "buffer"]),
        ("habits that improve reading comprehension", ["summarise", "questions", "annotate"]),
        ("how to revise mathematics effectively", ["problems", "derive", "mistakes"]),
        ("ways to prepare for a coding interview", ["patterns", "whiteboard", "complexity"]),
        ("how to study with a group productively", ["agenda", "roles", "quiz"]),
    ],
    "food": [
        ("healthy breakfast ideas", ["oats", "eggs", "yoghurt"]),
        ("quick weeknight dinner ideas", ["pasta", "stirfry", "leftovers"]),
        ("ways to reduce food waste at home", ["freezer", "portions", "labels"]),
        ("a beginner grocery list for one person", ["rice", "onions", "beans"]),
        ("tips for meal prepping on a Sunday", ["containers", "batch", "labels"]),
        ("snacks to bring on a hike", ["nuts", "raisins", "jerky"]),
        ("how to make a simple soup better", ["stock", "acid", "herbs"]),
        ("ways to cook more vegetables", ["roast", "seasoning", "texture"]),
        ("what to keep in a small kitchen", ["skillet", "knife", "board"]),
        ("ideas for a packed school lunch", ["fruit", "sandwich", "water"]),
    ],
    "career": [
        ("reasons to learn Python", ["libraries", "jobs", "automation"]),
        ("tips for a first job interview", ["research", "questions", "punctual"]),
        ("how to write a better CV", ["metrics", "tailor", "concise"]),
        ("ways to grow a professional network", ["events", "followup", "introductions"]),
        ("how to ask for a raise", ["evidence", "timing", "market"]),
        ("what to do in the first week of a new job", ["listen", "notes", "introduce"]),
        ("ways to improve at public speaking", ["practice", "pauses", "recording"]),
        ("how to run a useful one-to-one meeting", ["agenda", "feedback", "actions"]),
        ("skills worth learning for remote work", ["writing", "async", "boundaries"]),
        ("how to recover from a mistake at work", ["ownership", "fix", "prevent"]),
    ],
    "home": [
        ("a weekend chores list", ["laundry", "dishes", "vacuum"]),
        ("ways to make a small room feel bigger", ["mirrors", "light", "storage"]),
        ("a monthly home maintenance checklist", ["filters", "alarms", "drains"]),
        ("how to organise a cluttered desk", ["trays", "cables", "inbox"]),
        ("ways to lower an electricity bill", ["insulation", "thermostat", "standby"]),
        ("what to do before guests arrive", ["towels", "tidy", "snacks"]),
        ("how to set up a home workspace", ["chair", "monitor", "lighting"]),
        ("ways to keep a kitchen clean daily", ["counters", "sink", "bins"]),
        ("a checklist before moving house", ["utilities", "address", "inventory"]),
        ("how to care for houseplants", ["watering", "drainage", "sunlight"]),
    ],
    "fitness": [
        ("ways to build a running habit", ["schedule", "shoes", "rest"]),
        ("a beginner home workout plan", ["squats", "planks", "warmup"]),
        ("how to improve sleep quality", ["routine", "screens", "caffeine"]),
        ("ways to stay active at a desk job", ["stretch", "walk", "posture"]),
        ("how to prepare for a first 5k", ["pacing", "intervals", "hydration"]),
        ("ways to reduce daily stress", ["breathing", "walk", "journal"]),
        ("how to stretch safely after exercise", ["hold", "breathe", "hamstrings"]),
        ("ways to drink more water each day", ["bottle", "reminders", "meals"]),
        ("how to start strength training", ["form", "progression", "recovery"]),
        ("habits that improve posture", ["screen", "shoulders", "core"]),
    ],
}

FORBIDDEN_POOL = ["very", "really", "great", "amazing", "simply", "just"]
ENDS_WITH_POOL = ["hope this helps", "that is all", "good luck"]
LANGUAGES = {"es": "Spanish", "fr": "French", "de": "German"}


# ----------------------------------------------------------------- constraint text

def instruction_for(spec):
    """
    The natural-language instruction for a constraint. Worded to match its verifier
    exactly, so the model is never asked for something different from what is checked.
    """
    t = spec["type"]
    if t == "item_count":
        return "Give exactly {} items as a bulleted list, one item per line.".format(spec["n"])
    if t == "required_keyword":
        return "At least one item must mention the word '{}'.".format(spec["word"])
    if t == "forbidden_word":
        return "Do not use the word '{}' anywhere in your answer.".format(spec["word"])
    if t == "word_limit":
        return "Keep the whole answer to at most {} words.".format(spec["max_words"])
    if t == "case":
        if spec["mode"] == "lower":
            return "Write the entire answer in lowercase letters only."
        return "Capitalize The First Letter Of Every Word."
    if t == "ends_with":
        return "End your answer with the exact phrase '{}'.".format(spec["phrase"])
    if t == "language":
        return "Write the entire answer in {}.".format(LANGUAGES[spec["lang"]])
    raise ValueError("unknown constraint type: " + repr(t))


def short_name(spec):
    """How the retraction message refers to a constraint, in plain user language."""
    t = spec["type"]
    if t == "item_count":
        return "exact number of items"
    if t == "required_keyword":
        return "'{}' requirement".format(spec["word"])
    if t == "forbidden_word":
        return "banned word"
    if t == "word_limit":
        return "word limit"
    if t == "case":
        return "capitalisation rule"
    if t == "ends_with":
        return "closing phrase"
    if t == "language":
        return "language requirement"
    raise ValueError("unknown constraint type: " + repr(t))


# List format is a fixed property of the testbed, not a constraint (DECISIONS.md D11).
# Every task is answered as a list so that the rewind policies always have a line boundary
# to rewind to. Without it, rewind-line kept nothing at all on 40% of prose responses and
# silently became an unmerged restart.
LIST_FORMAT = "Answer as a bulleted list, one item per line."


def build_prompt(topic, constraints):
    parts = [instruction_for(c) for c in constraints]
    # An item_count instruction already asks for a bulleted list; don't say it twice.
    if not any(c["type"] == "item_count" for c in constraints):
        parts.insert(0, LIST_FORMAT)
    return "Give me {}. ".format(topic) + " ".join(parts)


# ----------------------------------------------------------------- generation

def _word_limit_for(n_items):
    """
    Headroom for the largest item count a revision can produce (n + 2).

    Without this, revising 3 items up to 5 would silently make the word limit
    unsatisfiable, and the resulting failure would be an artefact of task design rather
    than of the recovery policy. See DECISIONS.md (D5).
    """
    return (n_items + 2) * WORDS_PER_ITEM


def _candidate_constraints(rng, keywords):
    """All constraint specs this topic could carry, grouped for independent sampling."""
    n = rng.choice([3, 4, 5])
    return {
        "count": {"type": "item_count", "n": n},
        "lexical_include": rng.choice([
            {"type": "required_keyword", "word": rng.choice(keywords)},
            {"type": "ends_with", "phrase": rng.choice(ENDS_WITH_POOL)},
        ]),
        "lexical_exclude": {"type": "forbidden_word", "word": rng.choice(FORBIDDEN_POOL)},
        "length": {"type": "word_limit", "max_words": _word_limit_for(n)},
        "case": {"type": "case", "mode": rng.choice(["lower", "title"])},
        "language": {"type": "language", "lang": rng.choice(sorted(LANGUAGES))},
    }


# A language constraint cannot coexist with English-word constraints on the same task.
_INCOMPATIBLE = {"language": {"lexical_include", "lexical_exclude"}}

# Reviewer-requested addition: also keep `case` off the same task as `ends_with`.
#
# The pairing is NOT unsatisfiable - `check_ends_with` lowercases both sides, so
# "Hope This Helps" under title case passes. But "ends with the exact phrase" reads as
# case-sensitive to a human, so the pair is a reliable source of manufactured
# disagreement in hand-labelling, and it is worth designing out of future task sets.
#
# Held behind a flag, default OFF, deliberately. Turning it on changes tasks.jsonl, and
# every one of the 16,500 completed qwen rows is keyed to the current task set - the run
# would have to be repeated to stay meaningful. The correct sequence is to enable this for
# a NEW task set, not to retrofit it onto a finished one. 31/300 tasks (10.3%) carry the
# pair today; see DECISIONS.md.
RULES_V2_EXCLUDE_CASE_ENDSWITH = False


def _incompatible_map():
    m = dict(_INCOMPATIBLE)
    if RULES_V2_EXCLUDE_CASE_ENDSWITH:
        m = dict(m)
        m["case"] = set(m.get("case", set())) | {"lexical_include"}
    return m


def _pick_axes(rng):
    """Three distinct, mutually compatible axes."""
    inc = _incompatible_map()
    while True:
        axes = rng.sample(["count", "lexical_include", "lexical_exclude",
                           "length", "case", "language"], 3)
        bad = False
        for a in axes:
            if any(other in inc.get(a, ()) for other in axes):
                bad = True
                break
            if any(a in inc.get(other, ()) for other in axes):
                bad = True
                break
        if not bad:
            return axes


def _revise(rng, spec, keywords):
    """A changed value for an existing constraint, on the same axis."""
    t = spec["type"]
    if t == "item_count":
        return {"type": "item_count", "n": spec["n"] + rng.choice([-1, 1, 2])}
    if t == "required_keyword":
        other = [k for k in keywords if k != spec["word"]]
        return {"type": "required_keyword", "word": rng.choice(other)}
    if t == "forbidden_word":
        other = [w for w in FORBIDDEN_POOL if w != spec["word"]]
        return {"type": "forbidden_word", "word": rng.choice(other)}
    if t == "word_limit":
        return {"type": "word_limit", "max_words": max(20, spec["max_words"] - 12)}
    if t == "case":
        return {"type": "case", "mode": "title" if spec["mode"] == "lower" else "lower"}
    if t == "ends_with":
        other = [p for p in ENDS_WITH_POOL if p != spec["phrase"]]
        return {"type": "ends_with", "phrase": rng.choice(other)}
    if t == "language":
        other = [l for l in sorted(LANGUAGES) if l != spec["lang"]]
        return {"type": "language", "lang": rng.choice(other)}
    raise ValueError("unknown constraint type: " + repr(t))


def _additive(rng, used_axes, pool):
    """A brand-new constraint on an unused, compatible axis."""
    free = [a for a in pool
            if a not in used_axes
            and not any(o in _INCOMPATIBLE.get(a, ()) for o in used_axes)
            and not any(a in _INCOMPATIBLE.get(o, ()) for o in used_axes)]
    if not free:
        return None
    return pool[rng.choice(sorted(free))]


def make_interruptions(rng, constraints, pool, used_axes, keywords, phrase=None):
    """
    One interruption of each type. Each records:
      active  - the constraint set in force AFTER the interruption
      updated - the constraint the interruption is about (None for retraction)
      dropped - the constraint that became don't-care (retraction only)
      message - what the user says mid-stream

    `phrase` renders a constraint as user-facing text, defaulting to `instruction_for`. The
    prose stratum passes its own, because the list wording of `required_keyword` names an
    "item" -- a unit prose does not have, and naming it invites the model to produce the list
    the stratum exists to avoid.
    """
    phrase = phrase or instruction_for
    out = {}

    add_spec = _additive(rng, used_axes, pool)
    if add_spec is not None:
        out["additive"] = {
            "kind": "additive",
            "message": "Wait, also: " + phrase(add_spec),
            "active": list(constraints) + [add_spec],
            "updated": add_spec,
            "dropped": None,
        }

    i = rng.randrange(len(constraints))
    old = constraints[i]
    new = _revise(rng, old, keywords)
    revised = list(constraints)
    revised[i] = new
    out["revision"] = {
        "kind": "revision",
        "message": "Wait, actually: " + phrase(new),
        "active": revised,
        "updated": new,
        "dropped": old,
    }

    j = rng.randrange(len(constraints))
    kept = [c for k, c in enumerate(constraints) if k != j]
    out["retraction"] = {
        "kind": "retraction",
        "message": "Wait, never mind the {} - ignore that requirement.".format(
            short_name(constraints[j])),
        "active": kept,
        "updated": None,
        "dropped": constraints[j],
    }
    return out


def generate(seed=20260920, combos_per_topic=5):
    """Yield task dicts. 6 domains x 10 topics x combos_per_topic tasks."""
    rng = random.Random(seed)
    tid = 0
    for domain in sorted(DOMAINS):
        for topic, keywords in DOMAINS[domain]:
            seen = set()
            for _ in range(combos_per_topic):
                # Re-draw until this topic gets a constraint set it has not had before.
                for _attempt in range(50):
                    pool = _candidate_constraints(rng, keywords)
                    axes = _pick_axes(rng)
                    constraints = [pool[a] for a in axes]
                    key = tuple(sorted(describe(c) for c in constraints))
                    if key not in seen:
                        break
                seen.add(key)
                interruptions = make_interruptions(
                    rng, constraints, pool, set(axes), keywords)
                yield {
                    "task_id": "t{:04d}".format(tid),
                    "domain": domain,
                    "topic": topic,
                    "keywords": keywords,
                    "constraints": constraints,
                    "axes": [AXIS[c["type"]] for c in constraints],
                    "prompt": build_prompt(topic, constraints),
                    "interruptions": interruptions,
                }
                tid += 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=20260920)
    ap.add_argument("--combos", type=int, default=5)
    ap.add_argument("--out", default="tasks.jsonl")
    a = ap.parse_args()

    tasks = list(generate(a.seed, a.combos))
    with open(a.out, "w", encoding="utf-8") as f:
        for t in tasks:
            f.write(json.dumps(t, ensure_ascii=False) + "\n")

    n_int = sum(len(t["interruptions"]) for t in tasks)
    print("wrote {} tasks to {} (seed={})".format(len(tasks), a.out, a.seed))
    print("interruptions: {} ({:.2f} per task)".format(n_int, n_int / len(tasks)))
    from collections import Counter
    c = Counter(ct["type"] for t in tasks for ct in t["constraints"])
    print("constraint mix:", dict(sorted(c.items())))


if __name__ == "__main__":
    main()
