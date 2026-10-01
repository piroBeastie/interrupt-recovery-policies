"""
Unit tests for every verifier. PROJECT_RULES.md: "Verifiers get unit tests before any model run.
A wrong verifier poisons everything."

Each test states a case a model actually produces, not a synthetic string, so a failure
here means a real scoring bug.
"""
import pytest

from interrupt import verifiers as V


# ------------------------------------------------------------------ helpers

def test_count_items_dash_star_bullet_and_numbers():
    assert V.count_items("- one\n- two\n- three") == 3
    assert V.count_items("* one\n* two") == 2
    assert V.count_items("• one\n• two") == 2
    assert V.count_items("1. one\n2. two\n3. three") == 3
    assert V.count_items("1) one\n2) two") == 2


def test_count_items_ignores_prose_and_blank_markers():
    assert V.count_items("Here is a list about dashes - inline.") == 0
    assert V.count_items("-\n-\n") == 0, "a bare marker with no content is not an item"
    assert V.count_items("") == 0
    assert V.count_items("Sure! Here you go:\n- one\n- two") == 2


def test_count_items_tolerates_indentation_and_crlf():
    assert V.count_items("  - one\n  - two") == 2
    assert V.count_items("- one\r\n- two") == 2


def test_count_words_excludes_bullet_markers():
    # Six real words; the "-" markers must not inflate the count.
    assert V.count_words("- alpha beta\n- gamma delta\n- epsilon zeta") == 6
    assert V.count_words("1. alpha beta\n2. gamma delta") == 4


def test_count_words_counts_hyphenated_as_one():
    assert V.count_words("- a 3-day trip") == 3


def test_strip_bullets_leaves_content():
    assert V.strip_bullets("- one\n2. two") == "one\ntwo"


# ------------------------------------------------------------------ item_count

def test_item_count_exact():
    spec = {"type": "item_count", "n": 3}
    assert V.check("- a\n- b\n- c", spec)
    assert not V.check("- a\n- b", spec)
    assert not V.check("- a\n- b\n- c\n- d", spec)


# ------------------------------------------------------------------ required_keyword

def test_required_keyword_is_case_insensitive():
    spec = {"type": "required_keyword", "word": "sunscreen"}
    assert V.check("- Pack Sunscreen", spec)
    assert V.check("- pack SUNSCREEN", spec)


def test_required_keyword_matches_across_punctuation():
    spec = {"type": "required_keyword", "word": "sunscreen"}
    assert V.check("- Bring sunscreen.", spec)
    assert V.check("- Bring sunscreen, a hat", spec)
    assert V.check("- (sunscreen)", spec)


def test_required_keyword_respects_word_boundaries():
    """The single most likely false positive: a prefix satisfying a longer requirement."""
    spec = {"type": "required_keyword", "word": "oats"}
    assert not V.check("- eat oat bars", spec), "'oat' must not satisfy 'oats'"
    assert V.check("- eat oats daily", spec)

    spec2 = {"type": "required_keyword", "word": "oat"}
    assert not V.check("- eat oats daily", spec2), "'oats' must not satisfy 'oat'"


def test_required_keyword_absent():
    assert not V.check("- a\n- b", {"type": "required_keyword", "word": "sleep"})


# ------------------------------------------------------------------ forbidden_word

def test_forbidden_word_is_satisfied_when_absent():
    spec = {"type": "forbidden_word", "word": "cheap"}
    assert V.check("- affordable options", spec)
    assert not V.check("- cheap options", spec)
    assert not V.check("- Cheap options", spec)


def test_forbidden_word_respects_word_boundaries():
    spec = {"type": "forbidden_word", "word": "cheap"}
    assert V.check("- cheaply made", spec), "'cheaply' does not contain the word 'cheap'"


# ------------------------------------------------------------------ word_limit

def test_word_limit_boundary_is_inclusive():
    text = "- alpha beta gamma"  # 3 words
    assert V.check(text, {"type": "word_limit", "max_words": 3})
    assert not V.check(text, {"type": "word_limit", "max_words": 2})


# ------------------------------------------------------------------ case

def test_case_lower_rejects_any_uppercase():
    spec = {"type": "case", "mode": "lower"}
    assert V.check("- pack sunscreen\n- bring a hat", spec)
    assert not V.check("- Pack sunscreen", spec)
    assert not V.check("- pack SPF", spec), "an acronym is still uppercase"


def test_case_lower_ignores_digits_and_punctuation():
    assert V.check("- 3 towels, 2 hats!", {"type": "case", "mode": "lower"})


def test_case_title_requires_every_word_capitalised():
    spec = {"type": "case", "mode": "title"}
    assert V.check("- Pack Sunscreen\n- Bring A Hat", spec)
    assert not V.check("- Pack sunscreen", spec)
    assert not V.check("- Pack Sunscreen\n- Bring a Hat", spec), "'a' must be capitalised too"


def test_case_title_skips_bullets_and_numbers():
    spec = {"type": "case", "mode": "title"}
    assert V.check("1. Pack Sunscreen\n2. Bring Water", spec)
    assert V.check("- 3 Towels Needed", spec), "a leading digit word has no letter to check"


def test_case_title_on_empty_text_is_false():
    assert not V.check("", {"type": "case", "mode": "title"})


def test_case_unknown_mode_raises():
    with pytest.raises(ValueError):
        V.check("x", {"type": "case", "mode": "sentence"})


# ------------------------------------------------------------------ ends_with

def test_ends_with_ignores_trailing_punctuation_and_case():
    spec = {"type": "ends_with", "phrase": "hope this helps"}
    assert V.check("- a\n- b\nHope this helps.", spec)
    assert V.check("- a\nHOPE THIS HELPS!", spec)
    assert V.check("- a\nhope this helps", spec)


def test_ends_with_uses_last_nonempty_line():
    spec = {"type": "ends_with", "phrase": "hope this helps"}
    assert V.check("- a\nHope this helps.\n\n   \n", spec)
    assert not V.check("Hope this helps.\n- a trailing item", spec)


def test_ends_with_rejects_when_phrase_is_mid_line():
    spec = {"type": "ends_with", "phrase": "hope this helps"}
    assert not V.check("I hope this helps you a lot.", spec)


def test_ends_with_on_empty_text_is_false():
    assert not V.check("", {"type": "ends_with", "phrase": "hope this helps"})


# ------------------------------------------------------------------ language

def test_language_detects_each_target():
    es = "El objetivo de la lista es que el usuario pueda encontrar los elementos con facilidad."
    fr = "Le but de la liste est que vous pouvez trouver les elements avec une grande facilite."
    de = "Das Ziel von der Liste ist und sie sind mit dem Benutzer auf die Elemente nicht zu finden."
    en = "The goal of the list is that the user can find the items with a great deal of ease."
    assert V.check(es, {"type": "language", "lang": "es"})
    assert V.check(fr, {"type": "language", "lang": "fr"})
    assert V.check(de, {"type": "language", "lang": "de"})
    assert V.check(en, {"type": "language", "lang": "en"})


def test_language_rejects_wrong_target():
    en = "The goal of the list is that the user can find the items with a great deal of ease."
    assert not V.check(en, {"type": "language", "lang": "es"})
    assert not V.check(en, {"type": "language", "lang": "fr"})


def test_language_refuses_to_judge_short_text():
    """Fewer than 8 word tokens is not enough evidence; must not guess."""
    assert not V.check("- pan\n- leche", {"type": "language", "lang": "es"})
    assert V.detect_language("too short") == (None, 0.0)


def test_language_rejects_stopword_free_text():
    """A bare noun list clears no stopword floor, so it must not pass as any language."""
    bare = "alpha beta gamma delta epsilon zeta eta theta iota kappa"
    assert not V.check(bare, {"type": "language", "lang": "en"})


# --- regression: the single disagreement found in Phase 4 hand-validation -------------

def test_language_german_an_does_not_read_as_english():
    """
    REGRESSION. Real response from the qwen run, item 45 of the labelling sheet. German
    "an" is also the English indefinite article; it appeared twice, English and German tied
    at 0.10, and max() broke the tie alphabetically -> correct German scored as not-German.
    Caught by the human labeller, not by any test.
    """
    de = ("teile deine wissenswertesten einladungen auf linkedin. "
          "beteilige dich an online-forums-debatten und -diskussionen. "
          "organisiere oder teilnehme an wissensgetraenkten geselligkeiten.")
    assert V.check(de, {"type": "language", "lang": "de"}), \
        "German text must not be misread as English because of 'an'"
    assert not V.check(de, {"type": "language", "lang": "en"})


def test_language_refuses_an_exact_tie_rather_than_guessing():
    """
    A tie broken alphabetically is what produced the item-45 failure. The guard is a strict
    win only - deliberately minimal, because a wider margin was measured to reject far more
    correct answers (qwen language pass 87.8% -> 80.9%) than it rescued.
    """
    # "an" scores for both en and de; nothing else scores, so they tie exactly.
    tied = "alpha an beta an gamma delta epsilon zeta eta theta"
    toks = tied.split()
    scores = {l: sum(1 for t in toks if t in V._STOPWORDS[l]) / len(toks)
              for l in ("en", "es", "fr", "de")}
    ranked = sorted(scores.values(), reverse=True)
    if ranked[0] == ranked[1]:
        assert V.detect_language(tied)[0] is None, "an exact tie must not pick a winner"


def test_language_still_decides_when_one_side_wins_narrowly():
    """A narrow but real win must still be decided, or correct answers get rejected."""
    toks = ["der", "die", "das", "und", "the", "and", "alpha", "beta", "gamma", "delta"]
    text = " ".join(toks)
    best, _ = V.detect_language(text)
    assert best == "de", "4 German stopwords vs 2 English should decide for German"


def test_language_still_separates_the_four_targets_after_expansion():
    """The expanded lists must not blur the languages into each other."""
    cases = {
        "es": "el objetivo de la lista es que el usuario pueda encontrar los elementos.",
        "fr": "le but de la liste est que vous pouvez trouver les elements avec facilite.",
        "de": "das ziel von der liste ist und sie sind mit dem benutzer auf die elemente.",
        "en": "the goal of the list is that the user can find the items with great ease.",
    }
    for lang, text in cases.items():
        assert V.check(text, {"type": "language", "lang": lang}), lang
        for other in cases:
            if other != lang:
                assert not V.check(text, {"type": "language", "lang": other}), \
                    "{} text passed as {}".format(lang, other)


# ------------------------------------------------------------------ dispatch

def test_check_unknown_type_raises():
    with pytest.raises(ValueError):
        V.check("x", {"type": "no_such_constraint"})


def test_describe_is_stable_and_unique():
    specs = [
        {"type": "item_count", "n": 3},
        {"type": "required_keyword", "word": "oats"},
        {"type": "forbidden_word", "word": "cheap"},
        {"type": "word_limit", "max_words": 60},
        {"type": "case", "mode": "lower"},
        {"type": "ends_with", "phrase": "hope this helps"},
        {"type": "language", "lang": "es"},
    ]
    ids = [V.describe(s) for s in specs]
    assert len(set(ids)) == len(ids)
    assert ids[0] == "item_count=3"


def test_check_all_returns_one_entry_per_constraint():
    specs = [
        {"type": "item_count", "n": 2},
        {"type": "required_keyword", "word": "oats"},
    ]
    res = V.check_all("- oats\n- milk", specs)
    assert res == {"item_count=2": True, "required_keyword=oats": True}


def test_every_verifier_is_total_on_empty_string():
    """No verifier may raise on empty or whitespace input - runners must never crash."""
    specs = [
        {"type": "item_count", "n": 1},
        {"type": "required_keyword", "word": "x"},
        {"type": "forbidden_word", "word": "x"},
        {"type": "word_limit", "max_words": 5},
        {"type": "case", "mode": "lower"},
        {"type": "case", "mode": "title"},
        {"type": "ends_with", "phrase": "x"},
        {"type": "language", "lang": "en"},
    ]
    for s in specs:
        for text in ("", "   ", "\n\n"):
            assert isinstance(V.check(text, s), bool)


def test_axis_covers_every_verifier():
    """Task generation relies on AXIS to keep constraints independent."""
    assert set(V.AXIS) == set(V.VERIFIERS)
