"""Synthetic fixed-slot example. Replace this adapter for a real game."""
import argparse
import csv
import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SLOT_SIZE = 24
LINE_WIDTH = 80
SOURCE_TEXT = {"dialogue:0000": "Hi {PLAYER}!", "dialogue:0001": "Go.{BR}Yes?"}
CONTROL = {"{PLAYER}": (1, 24), "{BR}": (2, 0)}
TOKEN = re.compile(r"\{[^{}]+\}|.", re.DOTALL)


def csv_rows(path, required):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if not reader.fieldnames or not required <= set(reader.fieldnames):
            raise ValueError(f"{path}: missing CSV columns {sorted(required)}")
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"{path}:{reader.line_num}: malformed CSV row")
            yield row


def alphabet():
    table = {chr(code): (code, 6) for code in range(32, 127) if chr(code) not in "{}"}
    table.update(CONTROL)
    for row in csv_rows(ROOT / "data/demo/glyphs.csv", {"code", "char", "advance_px"}):
        code, char, width = int(row["code"], 16), row["char"], int(row["advance_px"])
        if not (0x80 <= code <= 0xFF and len(char) == 1 and width > 0):
            raise ValueError(f"Invalid synthetic glyph {row}")
        if char in table or any(code == item[0] for item in table.values()):
            raise ValueError(f"Duplicate synthetic glyph {row}")
        table[char] = code, width
    return table


def controls(text):
    return [token for token in TOKEN.findall(text) if token.startswith("{")]


def encode_slot(text, table):
    data = bytearray()
    width = 0
    for token in TOKEN.findall(text):
        if token not in table:
            raise ValueError(f"Unknown glyph or control {token!r}")
        code, advance = table[token]
        width = 0 if token == "{BR}" else width + advance
        if width > LINE_WIDTH:
            raise ValueError(f"Line width {width} exceeds {LINE_WIDTH} px")
        data.append(code)
    if len(data) >= SLOT_SIZE:
        raise ValueError(f"Text and terminator exceed {SLOT_SIZE} bytes")
    return bytes(data).ljust(SLOT_SIZE, b"\x00")


def decode_slots(data, table):
    if len(data) != len(SOURCE_TEXT) * SLOT_SIZE:
        raise ValueError("Unexpected synthetic fixture size")
    lookup = {code: token for token, (code, _) in table.items()}
    result = {}
    for i, text_id in enumerate(SOURCE_TEXT):
        slot = data[i * SLOT_SIZE:(i + 1) * SLOT_SIZE]
        payload, terminator, pad = slot.partition(b"\x00")
        if not terminator or any(pad) or any(code not in lookup for code in payload):
            raise ValueError(f"{text_id}: invalid slot encoding")
        result[text_id] = "".join(lookup[code] for code in payload)
    return result


def apply(csv_path, source, table):
    records = dict(source)
    seen = set()
    for row in csv_rows(csv_path, {"id", "source", "translation"}):
        text_id = row["id"]
        if text_id not in source or text_id in seen:
            raise ValueError(f"{text_id}: unknown or duplicate ID")
        seen.add(text_id)
        if row["source"] != source[text_id]:
            raise ValueError(f"{text_id}: source differs from baseline")
        translated = row["translation"] or source[text_id]
        if controls(translated) != controls(source[text_id]):
            raise ValueError(f"{text_id}: control order or count changed")
        try:
            encode_slot(translated, table)
        except ValueError as exc:
            raise ValueError(f"{text_id}: {exc}") from exc
        records[text_id] = translated
    return records


def write_output(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(data)


def write_csv(path, records):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["id", "source", "translation"])
        writer.writerows((text_id, original, records.get(text_id, ""))
                         for text_id, original in SOURCE_TEXT.items())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for name in ("fixture", "export", "build", "readback"):
        command = sub.add_parser(name)
        if name != "fixture":
            command.add_argument("source", type=Path)
        if name == "build":
            command.add_argument("csv", type=Path)
        command.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        table = alphabet()
        fixture = b"".join(encode_slot(text, table) for text in SOURCE_TEXT.values())
        if args.action == "fixture":
            write_output(args.output, fixture)
            return
        raw = args.source.read_bytes()
        if args.action != "readback" and digest(raw) != digest(fixture):
            raise ValueError("Input SHA-256 differs from the synthetic baseline")
        source = decode_slots(raw, table)
        if args.action == "export":
            write_csv(args.output, {})
        elif args.action == "readback":
            write_csv(args.output, source)
        else:
            records = apply(args.csv, source, table)
            data = b"".join(encode_slot(text, table) for text in records.values())
            write_output(args.output, data)
            if decode_slots(args.output.read_bytes(), table) != records:
                raise ValueError("Written file failed readback")
            print(f"source sha256 {digest(raw)}\noutput sha256 {digest(data)}")
    except (ValueError, OSError, csv.Error) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
