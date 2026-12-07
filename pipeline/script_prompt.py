"""Print the exact video prompt for one clip: CAMERA + the script's Prompt + LOCK + REMINDER, as one paragraph.

Usage:  python pipeline/script_prompt.py <character> <clip>
Reads   characters/<character>/scripts/[<nn>-]<clip>.md   (its "## Prompt" section)
        characters/<character>/scripts/_LOCK.md           ("## Camera", "## Lock", "## Reminder"; Lock is required)
Lines starting with "_" are notes and are not sent. Warnings go to stderr: a prompt over 3,000 characters (about
3,600 froze one provider's page), and words that went wrong in practice (docs/SCRIPT-PROMPTS.md, section 8).
See docs/SCRIPT-PROMPTS.md and docs/examples/.
"""
import re
import sys

from paths import GENERATED

MAX_CHARS = 3000
NEVER = ["jump", "leap", "somersault", "flip", "ultimate", "huge", "massive", "focused", "epic", "powerful",
         "gigantic", "arms spread", "flies through the air", "points at", "magic", "muzzle flash"]


def section(text: str, title: str, required: bool = True) -> str:
    m = re.search(rf"^## {title}.*?\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    if not m:
        if required:
            sys.exit(f"No '## {title}' section")
        return ""
    lines = [l for l in m.group(1).splitlines() if not l.strip().startswith("_")]
    return " ".join(" ".join(lines).split())


def warnings(prompt: str) -> list:
    out = []
    if len(prompt) > MAX_CHARS:
        out.append(f"{len(prompt)} characters: over {MAX_CHARS}; a very long prompt can freeze the provider's page")
    for word in NEVER:
        for m in re.finditer(rf"\b{re.escape(word)}", prompt, re.I):
            if not re.search(r"\b(no|never|without|nose)( \w+)?\s*$", prompt[max(0, m.start() - 20):m.start()], re.I):
                out.append(f"'{word}' at character {m.start()}: see docs/SCRIPT-PROMPTS.md, section 8")
                break
    return out


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    scripts = GENERATED / sys.argv[1] / "scripts"
    found = [p for p in scripts.glob("*.md") if re.sub(r"^\d+-", "", p.stem) == sys.argv[2]]
    if len(found) != 1:
        sys.exit(f"Expected one script named [<nn>-]{sys.argv[2]}.md in {scripts}, found {len(found)}")
    lock_file = (scripts / "_LOCK.md").read_text(encoding="utf-8")
    parts = [section(lock_file, "Camera", False), section(found[0].read_text(encoding="utf-8"), "Prompt"),
             section(lock_file, "Lock"), section(lock_file, "Reminder", False)]
    prompt = " ".join(p for p in parts if p)
    print(prompt)
    for w in warnings(prompt):
        print("warning: " + w, file=sys.stderr)


if __name__ == "__main__":
    main()
