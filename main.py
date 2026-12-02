"""Release Notes From Real Life — entri satu baris Akun 2 (v2).

Sudut baru total dibanding v1 Akun 2 (alarm/snooze) dan v2 Akun 1
(alarm/snooze): baterai HP yang penuh pagi hari lalu mati sebelum
tengah hari. Satu baris changelog, dirakit dari fragmen bernama,
divalidasi panjang (1-160 karakter) dan sha256, lalu ditulis langsung
ke entry.txt. Pure stdlib; tanpa network, tanpa secret, tanpa file lain.
"""

import hashlib
import os

# Fragmen bernama; dirakit oleh assemble_entry() — bukan satu literal utuh.
FRAG_VERSION = "v9.1.0"
FRAG_FIX = "Fixed: phone at 100% by 08:00, dead by 11:47."
FRAG_CAUSE = "Root cause identified as user."
FRAG_PLAN = "No fix planned."
FRAG_BUG_ID = "[BUG-0331]"

EXPECTED_LENGTH_CHARS = 112
EXPECTED_SHA256 = "1d18ea5562866475331a95ee93ed0202e22d603bedc95a63a4bda0ce0d11a6a6"


def assemble_entry():
    """Rakit satu baris changelog dari fragmen bernama."""
    parts = [FRAG_VERSION, "— " + FRAG_FIX, FRAG_CAUSE, FRAG_PLAN, FRAG_BUG_ID]
    return " ".join(parts)


def validate_entry(text):
    """Validasi panjang gate (1-160 karakter) dan sha256 isi + newline."""
    if not 1 <= len(text) <= 160:
        raise ValueError("entry length %d outside 1-160 chars" % len(text))
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if len(text) != EXPECTED_LENGTH_CHARS:
        raise ValueError("expected %d chars, got %d"
                         % (EXPECTED_LENGTH_CHARS, len(text)))
    blob = (text + "\n").encode("utf-8")
    digest = hashlib.sha256(blob).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError("sha256 mismatch: %s" % digest)
    return blob


def resolve_output_dir():
    """Direktori output dari env MAKEFUN_OUTPUT_DIR, fallback /output."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def write_entry(blob):
    """Tulis LANGSUNG ke entry.txt (bukan atomic-write) + chmod 0644."""
    out_dir = resolve_output_dir()
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "wb") as f:
        f.write(blob)
    os.chmod(path, 0o644)
    return path


def main():
    text = assemble_entry()
    blob = validate_entry(text)
    path = write_entry(blob)
    print("wrote %s (%d chars, sha256 %s)"
          % (path, len(text), EXPECTED_SHA256))


if __name__ == "__main__":
    main()
