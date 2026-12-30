"""Shift a UTF-8 SubRip track without changing cue text or line endings."""

import argparse
import re
from pathlib import Path

STAMP = r"[0-9]{2,}:[0-5][0-9]:[0-5][0-9],[0-9]{3}"
TIMING = re.compile(rf"([ \t]*)({STAMP})([ \t]+-->[ \t]+)({STAMP})([ \t].*)?")
BREAK = re.compile(r"(\r\n|\n|\r)")


def milliseconds(stamp):
    hours, minutes, seconds, fraction = map(int, re.split("[:,]", stamp))
    return ((hours * 60 + minutes) * 60 + seconds) * 1000 + fraction


def timestamp(ms):
    seconds, fraction = divmod(ms, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02},{fraction:03}"


def shift(text, offset):
    # Keep separators in odd slots so even mixed line endings survive.
    parts = BREAK.split(text)
    i = count = 0
    while i < len(parts):
        if not parts[i].strip():
            i += 2
            continue
        if not re.fullmatch(r"[0-9]+", parts[i].strip()):
            raise ValueError(f"line {i // 2 + 1}: expected a cue number")
        i += 2
        match = TIMING.fullmatch(parts[i]) if i < len(parts) else None
        if not match:
            raise ValueError(f"line {i // 2 + 1}: invalid SRT timing")
        indent, start, arrow, end, settings = match.groups("")
        left = milliseconds(start) + offset
        right = milliseconds(end) + offset
        if left < 0:
            raise ValueError(f"line {i // 2 + 1}: shift would start before zero")
        if right <= left:
            raise ValueError(f"line {i // 2 + 1}: end must follow start")
        parts[i] = indent + timestamp(left) + arrow + timestamp(right) + settings
        count += 1
        i += 2
        # A timing example in the caption itself is ordinary text.
        while i < len(parts) and parts[i].strip():
            if (parts[i].strip().isdigit() and i + 2 < len(parts)
                    and TIMING.fullmatch(parts[i + 2])):
                raise ValueError(f"line {i // 2 + 1}: missing blank line before cue")
            i += 2
    if not count:
        raise ValueError("no numbered cues found")
    return "".join(parts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("offset_ms", type=int, help="positive delays, negative advances")
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        original = args.source.read_bytes().decode("utf-8")
        bom = "\ufeff" if original.startswith("\ufeff") else ""
        result = bom + shift(original[len(bom):], args.offset_ms)
        with args.destination.open("xb") as output:
            output.write(result.encode("utf-8"))
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
