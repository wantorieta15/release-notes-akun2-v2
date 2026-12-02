#!/usr/bin/env python3
"""Release Notes From Real Life — entri satu baris Akun 2 (v2, revisi).

Revisi struktural penuh dari main.py builder: entri yang sama persis
(baterai HP penuh pukul 08:00, mati pukul 11:47, penyebab: user,
tanpa rencana perbaikan) kini dirakit lewat objek ChangelogLine yang
menyimpan field-field changelog sebagai data, dirender oleh formatter
terpisah, lalu dilewatkan rangkaian validator independen sebelum
ditulis. Tidak ada satu baris pun teks entri yang berubah; yang berubah
hanya cara kode menyusun, memeriksa, dan menulisnya.

Pure stdlib; tanpa network, tanpa secret, tanpa file lain.
"""

import hashlib
import os
import sys

# --- Konstanta gate (kit) -------------------------------------------------
GATE_MIN_CHARS = 1
GATE_MAX_CHARS = 160
EXPECTED_CHARS = 112
EXPECTED_SHA256 = "1d18ea5562866475331a95ee93ed0202e22d603bedc95a63a4bda0ce0d11a6a6"
ENTRY_FILENAME = "entry.txt"
NEWLINE = "\n"

# --- Data changelog -------------------------------------------------------
# Field-field changelog sebagai data mentah; urutan render ditentukan
# FIELD_ORDER di bawah, bukan urutan penulisan dict ini.
CHANGELOG_FIELDS = {
    "version": "v9.1.0",
    "summary": "Fixed: phone at 100% by 08:00, dead by 11:47.",
    "cause": "Root cause identified as user.",
    "plan": "No fix planned.",
    "ticket": "[BUG-0331]",
}
FIELD_ORDER = ("version", "summary", "cause", "plan", "ticket")
FIELD_SEPARATOR = " "
VERSION_SUMMARY_JOIN = "— "


class ChangelogLine:
    """Satu baris changelog: data field + aturan render + self-check."""

    def __init__(self, fields, order):
        self._fields = dict(fields)
        self._order = tuple(order)

    def render(self):
        """Gabungkan field-field sesuai FIELD_ORDER jadi satu baris."""
        rendered = []
        for key in self._order:
            value = self._fields[key]
            if key == "summary":
                # Em-dash menempel pada summary, bukan pada version.
                value = VERSION_SUMMARY_JOIN + value
            rendered.append(value)
        return FIELD_SEPARATOR.join(rendered)


class EntryValidator:
    """Rangkaian pemeriksaan independen; tiap check gagal -> SystemExit."""

    def __init__(self, expected_chars, expected_sha256):
        self.expected_chars = expected_chars
        self.expected_sha256 = expected_sha256

    def check_single_line(self, text):
        if "\n" in text or "\r" in text:
            raise ValueError("entry must be one line, got embedded newline")
        return text

    def check_gate_length(self, text):
        n = len(text)
        if not GATE_MIN_CHARS <= n <= GATE_MAX_CHARS:
            raise ValueError("gate length %d outside %d-%d chars"
                             % (n, GATE_MIN_CHARS, GATE_MAX_CHARS))
        return text

    def check_exact_length(self, text):
        if len(text) != self.expected_chars:
            raise ValueError("expected %d chars, got %d"
                             % (self.expected_chars, len(text)))
        return text

    def check_digest(self, blob):
        digest = hashlib.sha256(blob).hexdigest()
        if digest != self.expected_sha256:
            raise ValueError("sha256 mismatch: %s" % digest)
        return digest

    def run(self, text):
        """Jalankan semua check teks, lalu encode + check digest blob."""
        for check in (self.check_single_line,
                      self.check_gate_length,
                      self.check_exact_length):
            check(text)
        blob = (text + NEWLINE).encode("utf-8")
        digest = self.check_digest(blob)
        return blob, digest


class EntryWriter:
    """Penulis entry.txt: tulis langsung (bukan atomic) + chmod 0644."""

    def __init__(self, filename=ENTRY_FILENAME):
        self.filename = filename

    @staticmethod
    def output_dir():
        return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"

    def write(self, blob):
        out_dir = self.output_dir()
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, self.filename)
        handle = open(path, "wb")
        try:
            handle.write(blob)
        finally:
            handle.close()
        os.chmod(path, 0o644)
        return path

    @staticmethod
    def verify_on_disk(path, expected_sha256):
        """Baca ulang file hasil tulis; hash-nya harus sama."""
        with open(path, "rb") as handle:
            on_disk = handle.read()
        digest = hashlib.sha256(on_disk).hexdigest()
        if digest != expected_sha256:
            raise ValueError("on-disk sha256 mismatch: %s" % digest)
        return len(on_disk)


def build_line():
    line = ChangelogLine(CHANGELOG_FIELDS, FIELD_ORDER)
    return line.render()


def main(argv=None):
    text = build_line()
    validator = EntryValidator(EXPECTED_CHARS, EXPECTED_SHA256)
    blob, digest = validator.run(text)
    writer = EntryWriter()
    path = writer.write(blob)
    size = writer.verify_on_disk(path, EXPECTED_SHA256)
    sys.stdout.write(
        "wrote %s: %d chars, %d bytes, sha256 %s\n"
        % (path, len(text), size, digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
