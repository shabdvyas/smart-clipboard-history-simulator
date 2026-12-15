"""Smart Clipboard History Simulator - pure stdlib demo."""
import re
from collections import Counter
from dataclasses import dataclass, field


def detect_type(text):
    """Classify clipboard content into a useful category."""
    stripped = text.strip()
    if re.match(r"https?://\S+$", stripped):
        return "url"
    if re.match(r"[^@\s]+@[^@\s]+\.[^@\s]+$", stripped):
        return "email"
    if re.match(r"^-?\d+(\.\d+)?$", stripped):
        return "number"
    if any(token in stripped for token in ("def ", "class ", "import ", "=>", "{", "};")):
        return "code"
    if "\n" in stripped:
        return "multiline"
    return "text"


@dataclass
class ClipboardEntry:
    text: str
    copied_at: int
    kind: str = ""
    pinned: bool = False
    copy_count: int = 1

    def __post_init__(self):
        if not self.kind:
            self.kind = detect_type(self.text)

    @property
    def preview(self):
        one_line = " ".join(self.text.split())
        return one_line[:48] + ("..." if len(one_line) > 48 else "")

    @property
    def size_bytes(self):
        return len(self.text.encode("utf-8"))


@dataclass
class ClipboardHistory:
    capacity: int = 8
    entries: list = field(default_factory=list)
    total_copies: int = 0

    def copy(self, text, minute):
        """Add an item; duplicates bubble to the top instead of repeating."""
        self.total_copies += 1
        for entry in self.entries:
            if entry.text == text:
                entry.copy_count += 1
                entry.copied_at = minute
                self.entries.remove(entry)
                self.entries.insert(0, entry)
                return entry
        entry = ClipboardEntry(text=text, copied_at=minute)
        self.entries.insert(0, entry)
        self._prune()
        return entry

    def _prune(self):
        """Drop oldest unpinned entries beyond capacity."""
        while len(self.entries) > self.capacity:
            for entry in reversed(self.entries):
                if not entry.pinned:
                    self.entries.remove(entry)
                    break
            else:
                break

    def pin(self, keyword):
        for entry in self.entries:
            if keyword.lower() in entry.text.lower():
                entry.pinned = True
                return entry
        return None

    def search(self, keyword):
        key = keyword.lower()
        return [e for e in self.entries if key in e.text.lower()]

    def by_type(self, kind):
        return [e for e in self.entries if e.kind == kind]

    def statistics(self):
        kinds = Counter(e.kind for e in self.entries)
        total_bytes = sum(e.size_bytes for e in self.entries)
        most = max(self.entries, key=lambda e: e.copy_count) if self.entries else None
        return {
            "stored": len(self.entries),
            "total_copies": self.total_copies,
            "duplicates_saved": self.total_copies - len(self.entries),
            "total_bytes": total_bytes,
            "by_type": dict(kinds),
            "most_copied": most.preview if most else None,
        }

    def render(self):
        lines = []
        for i, e in enumerate(self.entries, 1):
            pin = " [PINNED]" if e.pinned else ""
            lines.append(f"{i:>2}. ({e.kind:<9}) x{e.copy_count} t={e.copied_at:>3}m{pin}  {e.preview}")
        return "\n".join(lines)


def main():
    history = ClipboardHistory(capacity=8)
    samples = [
        "https://shabdvyas.in",
        "hello@shabdvyas.in",
        "def train_model(data):\n    return model.fit(data)",
        "42.5",
        "Meeting notes for the AI bootcamp demo",
        "https://shabdvyas.in",
        "Remember to upload the portfolio screenshots",
        "import numpy as np",
        "https://github.com/shabdvyas",
        "hello@shabdvyas.in",
        "Quarterly report draft - final version",
    ]
    for minute, text in enumerate(samples, start=1):
        entry = history.copy(text, minute * 3)
        print(f"copied ({entry.kind:<9}) {entry.preview}")
    history.pin("Meeting notes")
    print("\n--- Clipboard history (newest first) ---")
    print(history.render())
    print("\nSearch 'shabdvyas':")
    for hit in history.search("shabdvyas"):
        print(f"  - {hit.preview} ({hit.kind})")
    print("\nURLs stored:", len(history.by_type("url")))
    stats = history.statistics()
    print("\n--- Statistics ---")
    for key, value in stats.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
