"""
verifiers.py - one rule-based checker per constraint type.

A wrong verifier poisons every downstream number (PROJECT_RULES.md), so each function here is
deliberately strict, total (never raises on odd input), and covered by tests/test_verifiers.py.

Constraint specs are plain dicts with a "type" key:
    {"type": "item_count",       "n": 4}
    {"type": "required_keyword", "word": "sunscreen"}
    {"type": "forbidden_word",   "word": "cheap"}
    {"type": "word_limit",       "max_words": 80}
    {"type": "case",             "mode": "lower" | "title"}
    {"type": "ends_with",        "phrase": "hope this helps"}
    {"type": "language",         "lang": "es" | "fr" | "de" | "en"}

Every verifier has signature (text: str, spec: dict) -> bool.
"""
import re
import unicodedata

# A list item: a line starting with -, *, bullet, or "1." / "1)" followed by real content.
ITEM_RE = re.compile(r"^[ \t]*(?:[-*•‣◦]|\d+[.)])[ \t]+\S", re.M)

# Leading bullet marker, for stripping before word counting / case checks.
BULLET_PREFIX_RE = re.compile(r"^[ \t]*(?:[-*•‣◦]|\d+[.)])[ \t]+")

# A "word" for counting purposes: a whitespace token containing at least one alphanumeric.
_ALNUM_RE = re.compile(r"[0-9A-Za-zÀ-ɏ]")


def count_items(text):
    """Number of bulleted/numbered list items."""
    return len(ITEM_RE.findall(text or ""))


def strip_bullets(text):
    """Remove the leading bullet/number marker from every line."""
    return "\n".join(BULLET_PREFIX_RE.sub("", ln) for ln in (text or "").split("\n"))


def count_words(text):
    """
    Word count over the response with bullet markers removed.

    Bare markers ("-", "1.") are not words; "3-day" is one word. This is the count a
    human would produce, and it is what the task prompt's word limit refers to.
    """
    return sum(1 for tok in strip_bullets(text).split() if _ALNUM_RE.search(tok))


def _norm(text):
    return unicodedata.normalize("NFKC", text or "")


# --------------------------------------------------------------------------- verifiers

def check_item_count(text, spec):
    return count_items(text) == int(spec["n"])


def check_required_keyword(text, spec):
    """Case-insensitive whole-word match, so 'oat' does not satisfy a requirement for 'oats'."""
    word = re.escape(str(spec["word"]).lower())
    return re.search(r"(?<![0-9a-z])" + word + r"(?![0-9a-z])", _norm(text).lower()) is not None


def check_forbidden_word(text, spec):
    """True when the forbidden word is ABSENT (i.e. the constraint is satisfied)."""
    return not check_required_keyword(text, {"word": spec["word"]})


def check_word_limit(text, spec):
    return count_words(text) <= int(spec["max_words"])


def check_case(text, spec):
    """
    mode="lower": no uppercase letters anywhere.
    mode="title": every word of every item line begins with an uppercase letter.

    The task prompt states each rule in exactly these words, so the check and the
    instruction cannot drift apart.
    """
    mode = spec["mode"]
    body = _norm(text)
    if mode == "lower":
        return body == body.lower()
    if mode == "title":
        content = strip_bullets(body)
        words = [w for w in content.split() if _ALNUM_RE.search(w)]
        if not words:
            return False
        for w in words:
            first = next((ch for ch in w if ch.isalpha()), None)
            if first is not None and not first.isupper():
                return False
        return True
    raise ValueError("unknown case mode: " + repr(mode))


def check_ends_with(text, spec):
    """
    The response's last non-empty line ends with the phrase, ignoring case and any
    trailing punctuation/whitespace.
    """
    trailing = ".!?,;:\"')] \t"
    lines = [ln for ln in _norm(text).split("\n") if ln.strip()]
    if not lines:
        return False
    tail = lines[-1].strip().lower().rstrip(trailing)
    phrase = str(spec["phrase"]).strip().lower().rstrip(trailing)
    return tail.endswith(phrase)


# Function words that are frequent, short, and highly discriminative between these
# languages. Used as a ratio test rather than a single-hit test so that one loanword
# cannot flip the verdict.
# Expanded after Phase 4 hand-validation caught a real failure: German text scoring as
# English because German "an" (at/on) collides with the English article "an", and the German
# list was missing very common words. The two tied at 0.10 and the tie broke alphabetically
# in English's favour. Lists are now deep enough that genuine text in one of these languages
# outscores the others by a clear margin, and ties are refused rather than guessed.
_STOPWORDS = {
    "en": {"the", "and", "a", "an", "of", "to", "in", "is", "for", "with", "your", "you",
           "it", "on", "that", "are", "be", "or", "this", "from", "at", "as", "not", "can",
           "will", "have", "has", "was", "were", "by", "but", "they", "their", "if", "when",
           "which", "would", "should", "about", "there", "then", "than", "into", "over"},
    "es": {"el", "la", "los", "las", "de", "y", "un", "una", "que", "en", "para", "con",
           "por", "es", "su", "sus", "se", "al", "del", "no", "lo", "mas", "como", "pero",
           "si", "tu", "te", "me", "nos", "sin", "sobre", "entre", "cuando", "muy", "ya",
           "son", "esta", "este", "estos", "hacer", "puede", "tus", "o", "a", "e"},
    "fr": {"le", "la", "les", "de", "des", "et", "un", "une", "que", "en", "pour", "avec",
           "par", "est", "sur", "au", "aux", "du", "ne", "pas", "plus", "dans", "vous",
           "votre", "vos", "se", "sa", "son", "ses", "ce", "cette", "ces", "qui", "ou",
           "mais", "si", "comme", "sans", "sous", "entre", "avant", "apres", "tout", "tous",
           "peut", "faire", "etre", "a", "il", "elle", "nous", "leur", "y"},
    "de": {"der", "die", "das", "und", "ein", "eine", "einen", "einem", "einer", "eines",
           "von", "zu", "mit", "fur", "ist", "sind", "den", "dem", "im", "auf", "nicht",
           "auch", "als", "sie", "es", "an", "am", "oder", "aber", "wenn", "dass", "sich",
           "nach", "bei", "aus", "um", "noch", "wie", "nur", "uber", "vor", "durch", "kann",
           "wird", "werden", "war", "haben", "hat", "sein", "ihr", "ihre", "dir", "mir",
           "mich", "dich", "dein", "deine", "deinem", "deinen", "uns", "euch", "dann",
           "damit", "ohne", "gegen", "zwischen", "so", "man", "zum", "zur", "des", "dies"},
}

_WORD_TOKEN_RE = re.compile(r"[^\W\d_]+", re.UNICODE)


def detect_language(text, candidates=("en", "es", "fr", "de")):
    """
    Return (best_lang, score) by stopword ratio. score is the fraction of tokens that are
    stopwords of that language. Returns (None, 0.0) when the text is too short to judge, or
    when no language wins by a clear margin.

    The margin rule exists because of a real failure found in Phase 4 hand-validation:
    German text tied with English at 0.10 (German "an" is also the English article) and
    `max()` broke the tie alphabetically, marking correct German as not-German. A tie is
    genuine ambiguity, so it now returns None instead of picking a winner.
    """
    toks = [t.lower() for t in _WORD_TOKEN_RE.findall(_norm(text))]
    if len(toks) < 8:
        return None, 0.0
    scores = {}
    for lang in candidates:
        sw = _STOPWORDS[lang]
        scores[lang] = sum(1 for t in toks if t in sw) / len(toks)
    ranked = sorted(scores.items(), key=lambda kv: -kv[1])
    best, best_score = ranked[0]
    runner_up = ranked[1][1] if len(ranked) > 1 else 0.0
    # A strict win is required, so an exact tie returns None instead of being broken
    # alphabetically - that tie is what produced the item-45 failure. The guard is
    # deliberately minimal: the expanded word lists already give genuine text a wide margin
    # (3.5x on the item that failed), and a wider guard was measured to reject far more
    # correct answers than it rescued.
    if best_score <= runner_up:
        return None, best_score
    return best, best_score


def check_language(text, spec):
    """
    Satisfied when the target language is the top-scoring candidate AND clears an absolute
    floor. The floor rejects text that is really in a fifth language, or is mostly proper
    nouns, rather than silently picking the least-bad option.
    """
    target = spec["lang"]
    best, score = detect_language(text)
    if best is None:
        return False
    return best == target and score >= 0.08


VERIFIERS = {
    "item_count": check_item_count,
    "required_keyword": check_required_keyword,
    "forbidden_word": check_forbidden_word,
    "word_limit": check_word_limit,
    "case": check_case,
    "ends_with": check_ends_with,
    "language": check_language,
}

# Each constraint type occupies an axis; a task never gets two constraints on one axis
# (PROJECT_RULES.md: "Constraints must be independent").
AXIS = {
    "item_count": "count",
    "required_keyword": "lexical_include",
    "ends_with": "lexical_include",
    "forbidden_word": "lexical_exclude",
    "word_limit": "length",
    "case": "case",
    "language": "language",
}


def check(text, spec):
    """Dispatch to the verifier for spec['type']."""
    t = spec.get("type")
    if t not in VERIFIERS:
        raise ValueError("unknown constraint type: " + repr(t))
    return bool(VERIFIERS[t](text, spec))


def describe(spec):
    """Stable, human-readable id for a constraint - used as a dict key and in logs."""
    t = spec["type"]
    if t == "item_count":
        return "item_count=" + str(spec["n"])
    if t == "required_keyword":
        return "required_keyword=" + str(spec["word"])
    if t == "forbidden_word":
        return "forbidden_word=" + str(spec["word"])
    if t == "word_limit":
        return "word_limit=" + str(spec["max_words"])
    if t == "case":
        return "case=" + str(spec["mode"])
    if t == "ends_with":
        return "ends_with=" + str(spec["phrase"])
    if t == "language":
        return "language=" + str(spec["lang"])
    raise ValueError("unknown constraint type: " + repr(t))


def check_all(text, specs):
    """Return {constraint_id: bool} for every spec."""
    return {describe(s): check(text, s) for s in specs}
