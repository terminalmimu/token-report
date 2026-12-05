#!/usr/bin/env python3
"""token_report: show characters, bytes and tokens for a text file."""
import argparse
import re
import unicodedata
from pathlib import Path

import tiktoken

ZERO_WIDTH = ["​", "‌", "‍", "﻿"]


def canonical(text):
    """Normalise text before it is filtered or sent to a model."""
    text = unicodedata.normalize("NFKC", text)
    for z in ZERO_WIDTH:
        text = text.replace(z, "")
    return re.sub(r"\s+", " ", text).strip()


def main():
    parser = argparse.ArgumentParser(description="Token report for a text file")
    parser.add_argument("file", help="path to a UTF-8 text file")
    parser.add_argument("--encoding", default="cl100k_base")
    parser.add_argument("--price", type=float, default=0.15,
                        help="example input price in USD per 1M tokens")
    parser.add_argument("--viz", action="store_true", help="show token pieces")
    args = parser.parse_args()

    try:
        raw = Path(args.file).read_text(encoding="utf-8")
        enc = tiktoken.get_encoding(args.encoding)
    except (OSError, ValueError) as e:
        raise SystemExit(f"[-] {e}")

    # disallowed_special=() treats markers like <|endoftext|> as normal text
    before = enc.encode(raw, disallowed_special=())
    clean = canonical(raw)
    ids = enc.encode(clean, disallowed_special=())
    size = len(clean.encode("utf-8"))

    print(f"File          : {args.file}")
    print(f"Encoding      : {args.encoding}")
    print(f"Tokens before : {len(before)}")
    print(f"Tokens after  : {len(ids)}")
    print(f"Characters    : {len(clean)}")
    print(f"Bytes         : {size}")
    print(f"Bytes/token   : {size / len(ids):.2f}" if ids else "Bytes/token   : n/a")
    print(f"Chars/token   : {len(clean) / len(ids):.2f}" if ids else "Chars/token   : n/a")
    print(f"Est. cost     : ${len(ids) * args.price / 1_000_000:.8f}")

    if args.viz:
        print("".join("[" + enc.decode([i]).replace(" ", "·") + "]" for i in ids))


if __name__ == "__main__":
    main()
