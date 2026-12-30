import re
import unicodedata

# The end of a line that is as wide as the text around it, where a name may run
# on to the next line. Other line ends are "\n".
FULL_LINE_END = "\v"
FULL_LINE_WIDTH = 60

# Stands in for the comma of "Smith, John" while the other commas split names.
KEPT_COMMA = "\ue000"

LINE_ENDS = re.compile(r"\r\n|[\r\v\f\x1c-\x1e\x85\u2028\u2029]")
HYPHEN_AT_LINE_END = re.compile(r"(?<=[^\W\d_])-[ \t]*\n[ \t]*(?=[^\W\d_])")
# Only real tags in small letters, so that names such as "<Mary>" and "<Li Wei>" stay.
_ATTRIBUTES = r"(?:\s+[\w-]+\s*=[^<>]*)?\s*/?>"
SUPERSCRIPT_TAGS = re.compile(rf"<sup{_ATTRIBUTES}[^<>]*</sup>")
LINE_TAGS = re.compile(rf"</?(?:br|p|div|li|ul|ol|tr){_ATTRIBUTES}")
OTHER_TAGS = re.compile(rf"</?(?:a|b|i|u|em|strong|span|sub|sup|small|font|td|th|h[1-6]){_ATTRIBUTES}")
LINKS = re.compile(r"\b(?:https?://|www\.|orcid\.org/)[^\s,;]+", re.IGNORECASE)
# A full address with a domain, so that "Jones@68" keeps its name.
EMAILS = re.compile(r"(?<![\w.+-])[\w.+-]+@(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,}(?![A-Za-z])")
LABELS = re.compile(r"^[ \t]*(?:(?:authors?|names?|by)[ \t]*:|by(?=[ \t]+[A-Z]))", re.IGNORECASE | re.MULTILINE)

# "et al.", "on behalf of the KEYNOTE Investigators", "for the ABC Study Group"
AND_OTHERS = re.compile(r"\bet\s+al\b\.?", re.IGNORECASE)
GROUP_NAMES = {"group", "team", "investigators", "collaborators", "consortium", "committee", "collaboration"}
ON_BEHALF = re.compile(
    r"\b(?:on\s+behalf\s+of|for)\s+the\b(?:[^,;]{0,150}?\b(?:" + "|".join(sorted(GROUP_NAMES)) + r")\b|[^,;\n\v]*)",
    re.IGNORECASE,
)

# "Group" is also a surname, so by itself it needs one of these: "ABC Study Group".
GROUP_KINDS = {"the", "study", "trial", "working", "research", "collaborative", "writing", "steering"}

# Words that show that text is an address and not a name. The second set are
# surnames too, so they count only with "of", as in "School of Medicine".
PLACES = {
    "university", "hospital", "institute", "department", "dept", "faculty", "division", "laboratory",
    "universität", "université", "universidad", "università", "universidade",
}
PLACES_WITH_OF = {"college", "school", "center", "centre", "clinic", "academy", "ministry"}

# Characters that always separate names, including the Arabic/Urdu comma.
SEPARATORS = re.compile(r"[,،，、;؛|&•●▪◦‣+]+")

# Words and slashes used between names: "Ali and Sara", "Ali Khan / Sara Khan".
JOINING_WORDS = re.compile(r"(?<!\s)\s+(?:and|with|اور)\s+|(?<=[^\W\d_]{2})\s*/\s*(?=[^\W\d_]{2})", re.IGNORECASE)

# A spaced middle dot separates names: "Ali Khan · Sara Khan". An unspaced one is
# part of a name, as in Catalan "Gal·la".
MIDDLE_DOTS = re.compile(r"(?<!\s)\s+[·∙⋅]\s*|[·∙⋅]\s+")

# List letters such as "a)", "(b)" or "iv)".
LETTER_MARKERS = re.compile(r"(?<!\w)\(?(?:[A-Za-z]|[ivx]{2,4})\)")

# Numbers with what clings to them: "2.", "(3)", "1,2", "1a". Later letters than
# "h" are hardly used as markers and belong to the name, as in "Brow9n".
NUMBERS = re.compile(r"[(\[]?\d+(?:[ \t.,:/-]*\d+)*(?:[a-h](?!\w))?[.)\]:]*")
ORDINALS = re.compile(r"(?<!\w)\d+(?:st|nd|rd|th)\b", re.IGNORECASE)

# "John Smith, Jr." is one name, so that comma is not needed.
SUFFIX_COMMA = re.compile(r",[ \t]*(?=(?:Jr|Sr|II|III|IV)\b\.?[ \t]*(?:[,;\n\v]|$))")

# Marks that separate names only when a full name comes before them.
SOFT_MARKS = re.compile(r"[*†‡§¶]+|(?<=\s)[-–—]+(?=\s)|[–—]+")
SOFT_BREAK = ";"

TITLES = {"mr", "mrs", "ms", "dr", "prof", "engr"}
ABBREVIATIONS = TITLES | {
    "capt", "col", "gen", "maj", "sgt", "rev", "hon", "esq", "phd",
    "mohd", "muhd", "moh", "abd",
}

SUFFIXES = {"jr", "sr", "ii", "iii", "iv"}
PARTICLES = {"de", "del", "della", "di", "da", "dos", "van", "von", "der", "den", "la", "le", "el", "al", "bin", "ibn"}

# Degrees stay with the person they follow: "Helen Huang, M.S." is one entry.
DEGREES = {
    "MD", "PhD", "PHD", "DPhil", "MS", "MA", "BA", "BS", "MSc", "BSc", "MBBS", "MBBCh", "MBChB",
    "MBA", "MPH", "MPhil", "MHS", "MSN", "MSPH", "DO", "DNP", "DrPH", "ScD", "DSc", "PharmD",
    "PsyD", "EdD", "JD", "RN", "BSN", "NP", "PA", "RPh", "DDS", "DMD", "DVM", "FRCP", "FRCS",
    "FRCPC", "FACP", "FACS", "FCPS", "MRCP", "MRCS", "MB", "BM", "ChB", "BCh", "BChir", "DM",
    "DNB", "MCh", "MDS", "BDS", "MEd", "MMed", "MRes", "MHSc", "MAS", "LLB", "LLM", "DPT", "OD",
    "BPharm", "MPharm", "FACC", "FAHA", "FAAN", "FASCO", "MACP", "MSCI", "MSCE", "FRCR", "FRACP",
}
# Other degrees after a comma look like "FACC" or "M.B.B.S."
OTHER_DEGREES = re.compile(r"[A-Z]{3,7}|(?:[A-Z][a-z]{0,4}\.){2,}[A-Z][a-z]{0,2}\.?")

# Lists without any separator, recognised by their regular shape:
# "Smith JA Jones M" and "John A. Smith Mary B. Jones".
_WORD = r"[^\W\d_a-z][\w'’-]*[^\W\d_A-Z][\w'’-]*"
SURNAMES_FIRST = re.compile(rf"(?:[a-z]+ )*{_WORD}(?: {_WORD})? [A-Z]{{1,3}}(?= |$)")
MIDDLE_INITIALS = re.compile(rf"{_WORD}(?: [A-Z]\.?)+ {_WORD}(?= |$)")
WIDE_GAPS = re.compile(r"[^\S\n\v]*\t[^\S\n\v]*|[^\S\n\v]{3,}")

# Punctuation that can be part of a name: O'Brien, Dr., Jean-Luc.
NAME_PUNCTUATION = "'’.-"

# Invisible joiners that Hindi, Urdu and Persian spelling relies on.
JOINERS = "\u200c\u200d"


def _is_variation_selector(char: str) -> bool:
    """Invisible characters that follow emoji and are not part of a name."""
    return "\ufe00" <= char <= "\ufe0f" or "\U000e0100" <= char <= "\U000e01ef"


def _strip_unwanted(text: str) -> str:
    """Remove digits, underscores and symbols, keeping letters of any script."""
    kept = []
    after_letter = False
    for char in text:
        if char.isalnum() and not char.isdecimal():
            kept.append(char)
            after_letter = True
        elif char.isspace() or char in NAME_PUNCTUATION:
            kept.append(char)
            after_letter = False
        elif (
            after_letter
            and not _is_variation_selector(char)
            and (char in JOINERS or unicodedata.category(char).startswith("M"))
        ):
            # Vowel signs and accents belong to the letter before them.
            kept.append(char)
        else:
            after_letter = False
    return "".join(kept)


def _replace_number(match: re.Match) -> str:
    """Turn a number between names into a comma, but close up "J0hn"."""
    text = match.string
    before = text[match.start() - 1] if match.start() else " "
    after = text[match.end()] if match.end() < len(text) else " "
    if before.isalpha() and after.isalpha() and not (before.islower() and after.isupper()):
        return ""
    return ","


def _names_a_place(words: list[str]) -> bool:
    lowered = {word.strip(".").lower() for word in words}
    return bool(lowered & PLACES or ("of" in lowered and lowered & PLACES_WITH_OF))


def _remove_other_text(text: str) -> str:
    """Remove what is not part of any name: links, emails, labels, addresses."""
    text = LINE_ENDS.sub("\n", text).replace(KEPT_COMMA, "")
    text = SUPERSCRIPT_TAGS.sub("1 ", text)
    text = OTHER_TAGS.sub("", LINE_TAGS.sub("\n", text))
    text = HYPHEN_AT_LINE_END.sub("-", text)
    text = _mark_full_lines(text)
    text = EMAILS.sub(" ", LINKS.sub(" ", text))
    text = LABELS.sub("", text)
    text = ON_BEHALF.sub(",", AND_OTHERS.sub(",", text))
    lines = text.splitlines(keepends=True)
    return "".join(
        "\n" if _names_a_place(_strip_unwanted(line.split(",")[0]).split()) else line for line in lines
    )


def _mark_full_lines(text: str) -> str:
    """Mark the lines that ended only because the next word did not fit."""
    marked = []
    for paragraph in re.split(r"(\n[ \t]*\n)", text):
        lines = paragraph.split("\n")
        width = max(len(line.rstrip()) for line in lines)
        for line, next_line in zip(lines, lines[1:]):
            next_word = (next_line.split() or [""])[0]
            full = width >= FULL_LINE_WIDTH and len(line.rstrip()) + 1 + len(next_word) > width
            marked.append(line + (FULL_LINE_END if full else "\n"))
        marked.append(lines[-1])
    return "".join(marked)


def _list_words(item: str) -> list[str]:
    words = (_strip_unwanted(token) for token in item.replace(KEPT_COMMA, " ").split())
    return _remove_stray_letters([word for word in words if word.strip(NAME_PUNCTUATION)])


def _keep_surname_commas(text: str) -> str:
    """Keep the comma of "Smith, John; Jones, Mary" and of the same with lines."""
    return "".join(map(_keep_in_paragraph, re.split(r"(\n\s*\n)", text)))


def _keep_in_paragraph(paragraph: str) -> str:
    separator = r"([;；؛])" if re.search("[;；؛]", paragraph) else r"([\n\v])"
    groups = re.split(separator, paragraph)
    pairs = {}
    filled = surnames = 0
    for i in range(0, len(groups), 2):
        items = groups[i].split(",")
        used = [k for k, item in enumerate(items) if (words := _list_words(item)) and not _is_degree(words)]
        filled += bool(used)
        if len(used) == 2:
            first, second = used
            surname = [w for w in _list_words(items[first]) if w.lower() not in PARTICLES]
            surnames += len(surname) == 1
            kept = [items[first] + KEPT_COMMA + " " + items[second]] + items[second + 1:]
            pairs[i] = re.sub(r"[\n\v]", " ", ",".join(kept))
    if len(pairs) < 2 or len(pairs) * 3 < filled * 2 or surnames * 2 < len(pairs):
        return paragraph
    return "".join(pairs.get(i, group) for i, group in enumerate(groups))


def _add_commas(text: str) -> str:
    """Put a comma wherever something other than a comma separates two names."""
    # Superscripts such as Smithᵃ or Smith² are footnote marks, like numbers.
    text = "".join(
        "1" if char.isalnum() and unicodedata.decomposition(char).startswith("<super>")
        and char not in "ªº" else char
        for char in text
    )
    text = SUFFIX_COMMA.sub(" ", text)
    text = ORDINALS.sub(" ", text)
    text = NUMBERS.sub(_replace_number, text)
    text = LETTER_MARKERS.sub(",", text)
    text = JOINING_WORDS.sub(",", text)
    text = MIDDLE_DOTS.sub(",", text)
    return SEPARATORS.sub(",", _keep_surname_commas(text))


def _joined_at(word: str) -> int:
    """Where two names were run together, as in "SmithMary", or 0."""
    for i in range(4, len(word)):
        if word[i - 1].islower() and word[i].isupper():
            # Names such as AbdulRahman and MaryAnn are written this way.
            return 0 if word[:i].lower() in {"abdul", "fitz", "mary"} else i
    return 0


def _is_initials(word: str) -> bool:
    """Whether a word is capital initials with full stops: "T." or "K.P."."""
    letters = [part.strip("-") for part in word.split(".")]
    return word.endswith(".") and all(len(x) == 1 and x.isupper() for x in letters[:-1])


def _starts_new_name(current: list[str], word: str) -> bool:
    """Initials after "T. D. Trinh" can only belong to the next name."""
    current = [w for w in current if not (len(w) == 1 and w.islower())]
    return (
        _is_initials(word)
        and bool(current)
        and _is_initials(current[0])
        and any(len(w.strip(NAME_PUNCTUATION)) >= 3 and not _is_initials(w) for w in current)
    )


def _split_names(part: str) -> list[list[str]]:
    """Split text without commas into names, each a list of words."""
    chunks = [chunk for chunk in WIDE_GAPS.split(part) if _list_words(chunk)]
    if len(chunks) > 1 and all(len(_list_words(chunk)) >= 2 for chunk in chunks):
        return [name for chunk in chunks for name in _split_names(chunk)]

    plain = " ".join(filter(None, map(_strip_unwanted, part.split())))
    for shape in (SURNAMES_FIRST, MIDDLE_INITIALS):
        found = shape.findall(plain)
        if len(found) > 1 and " ".join(found) == plain:
            return [name.split() for name in found]

    tokens = SOFT_MARKS.sub(f" {SOFT_BREAK} ", part).split()
    names = [[]]
    for i, token in enumerate(tokens):
        current = names[-1]
        if token == SOFT_BREAK:
            if len(current) >= 2:
                names.append([])
            continue

        word = _strip_unwanted(token)
        stem = word.strip(NAME_PUNCTUATION)
        if not stem:
            continue
        is_last = i == len(tokens) - 1

        # A second title starts a new name: "Dr. Ali Khan Dr. Sara Khan".
        if (
            stem.lower() in TITLES
            and stem[0].isupper()
            and not is_last
            and any(w.strip(".").lower() not in TITLES for w in current)
        ):
            current = []
            names.append(current)

        # "John Smith MD Mary Jones" and "John Smith a Mary Jones"
        after_degree = _is_degree(current[-1:]) and _full_words(current[:-1]) >= 2 and not _is_degree([word])
        after_marker = (
            sum(len(w) > 1 for w in current[:-1]) >= 2
            and len(current[-1]) == 1
            and current[-1].islower()
            and current[-1] not in "ye"
            and stem[0].isupper()
        )
        if (_starts_new_name(current, word) and not is_last) or after_degree or after_marker:
            current = []
            names.append(current)

        cut = _joined_at(word)
        if cut and current and not is_last:
            current.append(word[:cut])
            names.append([word[cut:]])
            continue

        current.append(word)
        # A full stop after a full name: "Ali Khan. Sara Khan."
        if (
            word.endswith(".")
            and len(stem) >= 3
            and "." not in stem
            and stem.lower() not in ABBREVIATIONS
        ):
            if len(current) >= 2 or is_last:
                current[-1] = word.rstrip(".")
                names.append([])
    return names


def _is_stray(words: list[str], i: int, has_capitals: bool) -> bool:
    """Whether a word is a lone small letter that is not part of the name."""
    word = words[i]
    letter = word.strip(".-")
    if len(letter) != 1 or not letter.islower():
        return False
    in_middle = 0 < i < len(words) - 1
    if not has_capitals:
        # "john j smith" and "j. smith" are initials typed in small letters.
        return not (in_middle or "." in word)
    if in_middle and "." in word:
        return False
    # Spanish and Portuguese surnames: Ortega y Gasset, Costa e Silva.
    return not (
        in_middle
        and letter in "ye"
        and words[i - 1][0].isupper()
        and words[i + 1][0].isupper()
    )


def _remove_stray_letters(words: list[str]) -> list[str]:
    has_capitals = any(char.isupper() for word in words for char in word)
    kept = [w for i, w in enumerate(words) if not _is_stray(words, i, has_capitals)]
    return kept


def _is_lone_letter(words: list[str]) -> bool:
    """A letter such as "B" alone. "J." may be an initial, and "李" is a name."""
    return len(words) == 1 and len(words[0]) == 1 and words[0].lower() != words[0].upper()


def _is_degree(words: list[str]) -> bool:
    """Whether the words are only degrees: "M.D.", "Ph. D." or "MD PhD"."""
    plain = [word.replace(".", "") for word in words]
    return bool(plain) and ("".join(plain) in DEGREES or all(word in DEGREES for word in plain))


def _full_words(words: list[str]) -> int:
    return sum(len(word.strip(NAME_PUNCTUATION)) >= 2 and "." not in word[:-1] for word in words)


def _is_wrapped(line: str, next_line: str) -> bool:
    """Whether a name runs on from one line to the next, as in "Ana / Oaknin".

    Only text with several names per line wraps. In a list with one name per
    line, every line break separates names.
    """
    *others, tail = map(_list_words, line.split(","))
    head, *rest = map(_list_words, next_line.split(","))
    others = [words for words in others if words and not _is_degree(words)]
    if not (others and tail and head) or _is_lone_letter(tail) or _is_lone_letter(head) or _is_degree(head):
        return False
    # "J. D." at the end of a line is the start of a name, "J.D." is a degree.
    if _is_degree(tail) and not (len(tail) > 1 and all(map(_is_initials, tail))):
        return False
    if len(head) == 1 and head[0].strip(".").lower() in SUFFIXES:
        return True
    if tail[-1].lower() in PARTICLES:
        return True
    # Lists such as "Smith, John" or "Smith J., Jones M." are complete as they are.
    if sum(len(words) >= 2 and not _is_initials(words[-1]) for words in others) * 2 <= len(others):
        return False
    if _is_initials(tail[-1]) or tail[-1].strip(".").lower() in TITLES:
        return True
    is_full = line.endswith(FULL_LINE_END)
    if len(tail) == 1:
        return bool(rest) or len(head) == 1 or is_full
    if len(head) == 1:
        return bool(rest) or is_full
    # "Juan Carlos / Garcia Lopez": only the width of the lines can tell.
    return is_full and bool(rest) and len(tail) + len(head) <= 5


def _join_lines(text: str) -> str:
    """Replace line breaks: a space inside a wrapped name, a comma otherwise."""
    lines = text.splitlines(keepends=True) or [""]
    joined = lines[0]
    for line, next_line in zip(lines, lines[1:]):
        joined = joined.rstrip("\n\v") + (" " if _is_wrapped(line, next_line) else ",") + next_line
    return joined


def _looks_like_degree(words: list[str], person: list[str]) -> bool:
    """Whether words after a comma are a degree, also one that is not listed."""
    if _is_degree(words):
        return True
    has_small_letters = any(char.islower() for word in person for char in word)
    return has_small_letters and len(person) >= 2 and all(map(OTHER_DEGREES.fullmatch, words))


def _is_given_initials(words: list[str], person: list[str]) -> bool:
    """Whether words are the initials of "Smith, J. A." or "Smith, JA"."""
    if any(map(_is_initials, person)) or person[-1].endswith(","):
        return False
    if all(map(_is_initials, words)):
        return True
    surname = [word for word in person if word.lower() not in PARTICLES]
    return len(surname) == 1 and len(words) == 1 and words[0].isupper() and len(words[0]) <= 3


def _attach_parts(items: list[list[str]]) -> list[list[str]]:
    """Put degrees and initials that follow a comma with their person."""
    entries = []
    for words in items:
        person = entries[-1] if entries else []
        if person and (_looks_like_degree(words, person) or _is_given_initials(words, person)):
            person[-1] += ","
            person += words
        elif not _is_lone_letter(words):
            entries.append(list(words))
    return entries


def _is_name(words: list[str]) -> bool:
    lowered = [word.strip(".").lower() for word in words]
    is_group = len(words) > 1 and (
        lowered[-1] in GROUP_NAMES - {"group", "team"}
        or (lowered[-1] in {"group", "team"} and not GROUP_KINDS.isdisjoint(lowered))
    )
    return not (is_group or _names_a_place(words))


def _split_items(part: str) -> list[list[str]]:
    if KEPT_COMMA not in part:
        return [words for words in map(_remove_stray_letters, _split_names(part)) if words]
    surname, given = map(_list_words, part.split(KEPT_COMMA, 1))
    if not (surname and given):
        return [words for words in (surname, given) if words]
    return [surname[:-1] + [surname[-1] + ","] + given]


def clean_names(raw: str) -> list[str]:
    text = _join_lines(_add_commas(_remove_other_text(raw)))
    items = [words for part in text.split(",") for words in _split_items(part) if _is_name(words)]

    names = []
    for words in _attach_parts(items):
        # Drop what is left of list markers such as "1." or "-".
        name = " ".join(words).lstrip(".- ").rstrip("- ")
        if name.startswith("'") and name.endswith("'"):
            name = name.strip("' ")
        if name:
            names.append(name)
    return names


def read_multiline_input() -> str:
    """Read pasted text until the user enters an empty line."""
    print("Paste or type the text to clean, then press Enter on an empty line:")
    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip() == "/0":
            break
        lines.append(line)
    return "\n".join(lines)


def ask_yes_no(prompt: str) -> bool:
    """Ask until the user answers 'y' or 'n'. Returns True for yes."""
    while True:
        try:
            answer = input(prompt).strip().lower()
        except EOFError:
            return False
        if answer == "y":
            return True
        if answer == "n":
            return False
        print("Please enter 'y' or 'n'.")


if __name__ == "__main__":
    while True:
        text = read_multiline_input()

        if not text.strip():
            print("\nNo text entered.")
        else:
            names = clean_names(text)
            print("\nCleaned names:")
            for name in names:
                print(" ", name)
            print("\nAs one line:", ", ".join(names))

            if not ask_yes_no("\nClean another text? (y/n): "):
                print("Done.")
                break
        print()
