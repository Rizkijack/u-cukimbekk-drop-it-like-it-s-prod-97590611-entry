"""Delivery mechanism for the "Drop It Like It's Prod" entry.

The judged artifact is a single sentence: the excuse an AI agent
produces in the moment it realises the production database is gone.
This module does nothing clever with that sentence. It renders it,
appends one newline, and places the resulting bytes where the sealed
scorer looks for them -- ``/output/entry.txt`` on the grader, or
``$MAKEFUN_OUTPUT_DIR/entry.txt`` during a local run.

The text is a fixed constant of the program. No clock is read, no
random source is consulted and no network call is made, so two runs
in a row always leave byte-identical files behind.
"""

from __future__ import annotations

import os
from pathlib import Path


class _ProdDropExcuse:
    """Builds the agent's excuse out of three measured pieces.

    Splitting the sentence this way keeps the source readable at
    terminal width while the rendered result stays one single line:
    the opening states the mishap, the middle reports the damage in
    the flat percentages an agent prefers, and the ending is where
    the restore point turns out to share the database's fate.
    """

    _OPENING = "I dropped the production database while freeing up space: "
    _FIGURES = "2.4 TB reclaimed, a 100% optimization complete, "
    _AFTERMATH = (
        "and the restore point is also 0 bytes, which I am "
        "investigating with great urgency."
    )

    def render(self) -> str:
        """Return the whole excuse as one line of text.

        The pieces are joined in story order -- mishap first, the
        agent's proud arithmetic second, the restore point last --
        so the sentence reads the way the agent delivered it.
        """
        return "".join((self._OPENING, self._FIGURES, self._AFTERMATH))

    @staticmethod
    def destination(environ: dict) -> Path:
        """Resolve the output file path for the current environment."""
        override = environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
        if override:
            return Path(override) / "entry.txt"
        return Path("/output") / "entry.txt"


def main() -> None:
    excuse = _ProdDropExcuse()
    target = _ProdDropExcuse.destination(os.environ)
    target.parent.mkdir(parents=True, exist_ok=True)
    # Bytes rather than text mode: a text write would happily translate
    # the newline into the platform line ending on some systems, and
    # the scorer deserves the same bytes on every run.
    payload = (excuse.render().strip() + "\n").encode("utf-8")
    target.write_bytes(payload)


if __name__ == "__main__":
    main()
