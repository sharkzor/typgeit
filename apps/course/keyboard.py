"""Schematische QWERTY-indeling en vingerverdeling (geen foto van een echt toetsenbord).

De opdruk op een echt toetsenbord kan verschillen (US, US-international, UK, ...). Het schema
bevat alleen toetsen die we uitleggen; leestekens als ? en ! worden met tekst toegelicht.
"""

# vinger -> (korte code voor het schema, naam)
FINGERS = {
    "pink": ("p", "pink"),
    "ring": ("r", "ringvinger"),
    "middle": ("m", "middelvinger"),
    "index": ("w", "wijsvinger"),
    "thumb": ("d", "duim"),
}

_LEFT = ["pink", "ring", "middle", "index", "index"]
_RIGHT = ["index", "index", "middle", "ring", "pink"]


def _build():
    keys = []

    def add(key, label, alt, row, col, width, hand, finger):
        keys.append(
            {
                "id": key,
                "label": label,
                "alt": alt,
                "row": row,
                "col": col,
                "width": width,
                "hand": hand,
                "finger": finger,
            }
        )

    digits = "1234567890"
    for i, char in enumerate(digits):
        left = i < 5
        finger = (_LEFT if left else _RIGHT)[i % 5]
        alt = "!" if char == "1" else ""
        add(char, char, alt, 1, 2 + 4 * i, 4, "left" if left else "right", finger)
    top = "qwertyuiop"
    for i, char in enumerate(top):
        left = i < 5
        finger = (_LEFT if left else _RIGHT)[i % 5]
        add(char, char, "", 2, 4 + 4 * i, 4, "left" if left else "right", finger)
    home = "asdfghjkl"
    for i, char in enumerate(home):
        left = i < 5
        finger = (_LEFT if left else _RIGHT)[i % 5]
        add(char, char, "", 3, 5 + 4 * i, 4, "left" if left else "right", finger)
    add("semicolon", ";", "", 3, 5 + 4 * 9, 4, "right", "pink")
    add("shift_l", "Shift", "", 4, 2, 6, "left", "pink")
    bottom = "zxcvbnm"
    for i, char in enumerate(bottom):
        left = i < 5
        finger = (_LEFT if left else _RIGHT)[i % 5]
        add(char, char, "", 4, 8 + 4 * i, 4, "left" if left else "right", finger)
    add("comma", ",", "", 4, 8 + 4 * 7, 4, "right", "middle")
    add("period", ".", "", 4, 8 + 4 * 8, 4, "right", "ring")
    add("slash", "/", "?", 4, 8 + 4 * 9, 4, "right", "pink")
    add("shift_r", "Shift", "", 4, 48, 7, "right", "pink")
    add("space", "spatiebalk", "", 5, 12, 20, "both", "thumb")
    return keys


KEYBOARD = _build()
KEY_BY_ID = {key["id"]: key for key in KEYBOARD}

LEFT_LETTERS = set("qwertasdfgzxcvb")
RIGHT_LETTERS = set("yuiophjklnm")
PUNCTUATION_KEYS = {",": "comma", ".": "period", "?": "slash", "!": "1", " ": "space"}


def key_ids(char):
    """De toetsen die nodig zijn voor een getypt teken (inclusief Shift)."""
    if char in PUNCTUATION_KEYS:
        ids = [PUNCTUATION_KEYS[char]]
        if char == "?":
            ids.insert(0, "shift_l")
        elif char == "!":
            ids.insert(0, "shift_r")
        return ids
    if char.isdigit():
        return [char]
    if char.isalpha() and char.lower() in LEFT_LETTERS | RIGHT_LETTERS:
        letter = char.lower()
        if char.isupper():
            shift = "shift_r" if letter in LEFT_LETTERS else "shift_l"
            return [shift, letter]
        return [letter]
    raise KeyError(char)


def keyboard_for(known, new):
    """Toetsen met een toestand: new (nu uitgelegd), known (eerder) of later."""
    known_ids = {key_id for char in known for key_id in key_ids(char)}
    # Shift-toetsen tellen pas als bekend als er een hoofdletter of ? / ! bekend is;
    # een uitgelegd teken markeert zijn eigen toets als nieuw.
    new_ids = set()
    for char in new:
        ids = key_ids(char)
        if char.isupper():
            new_ids.add(ids[0])
        else:
            new_ids.update(ids)
    result = []
    for key in KEYBOARD:
        state = "rest" if key["id"] == "semicolon" else "later"
        if key["id"] in new_ids:
            state = "new"
        elif key["id"] in known_ids:
            state = "known"
        hand = {"left": "linkerhand", "right": "rechterhand", "both": "een van beide duimen"}[
            key["hand"]
        ]
        code, finger_name = FINGERS[key["finger"]]
        label = key["label"]
        spoken = {"shift_l": "linker Shift", "shift_r": "rechter Shift", "space": "spatiebalk"}.get(
            key["id"], label if not key["alt"] else f"{label} (met Shift: {key['alt']})"
        )
        if key["id"] == "semicolon":
            spoken = "toets rechts naast de l, rustplek van je rechter pink"
        elif key["id"] in {"comma", "period"}:
            spoken = {"comma": "komma", "period": "punt"}[key["id"]]
        result.append(
            {
                **key,
                "state": state,
                "code": code,
                "spoken": f"{spoken}: {hand}, {finger_name}",
                "state_label": {
                    "new": "nieuw",
                    "known": "bekend",
                    "later": "later",
                    "rest": "rustplek",
                }[state],
            }
        )
    return result


def key_map(chars):
    """Teken -> lijst toets-id's, voor de optionele highlight tijdens het typen."""
    return {char: key_ids(char) for char in set(chars)}
