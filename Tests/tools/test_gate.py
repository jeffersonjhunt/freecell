#!/usr/bin/env python3
"""This repository's gate on the fleet's Mac runner: the workflow and the runbook.

Written by the sdlc skill's `forge.py gate init --mac`. Nothing here reaches a host, a Mac or the forge: the files
are read as text.

What is held:
- the workflow is the sdlc gate scaffold's Mac text at the version its first line names. Only this project's own
  values may differ: the default command (twice, one text), this test's path, and the gate job's time limit. Each
  is held to what `gate init` takes for it. A step edited by hand fails here;
- the workflow is the Mac one: no container, no image, no registry, no secret but the job's own token;
- no internal address is named in the workflow or the runbook.

    python3 -I <this file>        as a script: prints each failure, exit 1 when there is one
    pytest <this file>            the same checks

Standard library only. `forge.py gate init --check` compares this file with the installed scaffold too; the one
part it does not read is "this project's own", below.
"""

import hashlib
import json
import os
import re
import sys

SCAFFOLD = 3
# the SHA-256 of the scaffold's Mac workflow at that version, with this project's own values taken out again
PINNED = "9ab230a85e8c49db4d0b4c7828174dcb16916591ab2b66a0dcb9f3560f53d4e0"

# ---- this project's own: `gate init --check` does not read between these two lines ----
# Dotted words the runbook says that are no host (a file, a library), and public URLs it may name. A new dotted
# word or URL fails test_nothing_private until someone has looked at it and put it here.
SAYABLE_HERE = set()
URLS_HERE = ()
# ---- end of this project's own ----

WORKFLOW = os.path.join(".gitea", "workflows", "gate.yaml")
RUNBOOK = "tools/gate/README.md"               # where `gate init --mac` writes the runbook
VERSION_LINE = re.compile(r"# sdlc gate scaffold: (\d+)\n")
MAC_LINE = "# sdlc gate runner: mac"           # the workflow's third line: it is the Mac scaffold's
TOKENS = {"command": "@@COMMAND@@", "test": "@@TEST@@", "timeout": "@@TIMEOUT@@"}
TIMEOUT_DEFAULT, TIMEOUT_MOST = 90, 180        # minutes; the most is the runner's own limit for a job, 3 hours

# This project's own values, each by the places the scaffold writes it: (which, a pattern whose second group is
# the value, how many times). Everything outside these places is the scaffold's text. The command's two places
# are read first and taken out, so a command may hold any text, the other values' included.
COMMAND_SLOTS = (
    (r'(the check to run, from the repository\'s root"\n        default: )("[^\n]*")(\n)', 1),
    (r'(\n  GATE_DEFAULT_CMD: )("[^\n]*")(\n)', 1),
)
SLOTS = (
    ("test", r"(\A# sdlc gate scaffold: \d+\n# sdlc gate test: )([^\n]*)(\n)", 1),
    ("timeout", r"(This line is the gate job's time limit:\n    timeout-minutes: )([^\n]*)(\n)", 1),
)
SAID = {"timeout": "time limit"}


# What `forge.py gate init` takes for each value. A value read back from the workflow is held to the same.
def bad_command(text):
    """Why TEXT cannot be the gate's default command, or None."""
    if not text.strip():
        return "it is empty"
    if text != text.strip():
        return "it starts or ends with a space (a dispatch that names it would not give the same text)"
    if not text.isprintable():
        return "it holds a line break, a control character or a character that does not print: one line of text"
    if "${{" in text:
        return "it holds `${{`: the runner would read it as an expression of its own"
    return None


def bad_path(text):
    """Why TEXT cannot be a file's path inside the repository, or None."""
    if not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9._-]*(/[A-Za-z0-9_][A-Za-z0-9._-]*)*", text) or ".." in text.split("/"):
        return "a path inside the repository is letters, digits, `.`, `_`, `-` and `/`, no part starting with `.` or `-`"
    return None


def bad_timeout(text):
    """Why TEXT cannot be the gate job's time limit in minutes, or None."""
    if not re.fullmatch(r"[1-9][0-9]{0,2}", text) or int(text) > TIMEOUT_MOST:
        return (f"the gate job's time limit is whole minutes, 1 to {TIMEOUT_MOST}: the runner stops any job at "
                "3 hours, whatever the workflow says")
    return None


BAD = {"test": bad_path, "timeout": bad_timeout}


def taken_apart(text):
    """The workflow's TEXT as (this project's own values, the text with them taken out). The values: the command
    as the file writes it (a quoted scalar), the test's path, and the gate job's minutes. ValueError when a place
    is missing, two places differ, or a value is one `gate init` would not write."""
    found = {}

    def take(which, pattern, times, text):
        values = [m.group(2) for m in re.finditer(pattern, text)]
        if len(values) != times:
            raise ValueError(f"the {SAID.get(which, which)} is written {len(values)} times in a place where the "
                             f"scaffold writes it {times}")
        found.setdefault(which, set()).update(values)
        return re.sub(pattern, lambda m: m.group(1) + TOKENS[which] + m.group(3), text)

    for pattern, times in COMMAND_SLOTS:
        text = take("command", pattern, times, text)
    for which, pattern, times in SLOTS:
        text = take(which, pattern, times, text)
    for which, values in found.items():
        if len(values) != 1:
            raise ValueError(f"the {SAID.get(which, which)} is not one text everywhere: {sorted(values)}")
    own = {which: values.pop() for which, values in found.items()}
    try:
        command = json.loads(own["command"])
        if not isinstance(command, str) or json.dumps(command, ensure_ascii=False) != own["command"]:
            raise ValueError("it is not the quoted text `gate init` writes")
    except ValueError as e:
        raise ValueError(f"the command {own['command']!r} is not one `gate init` would write: {e}") from None
    why = bad_command(command)
    if why:
        raise ValueError(f"the command {command!r} is not one `gate init` would write: {why}")
    for which, bad in BAD.items():
        if bad(own[which]):
            raise ValueError(f"the {SAID.get(which, which)} {own[which]!r} is not one `gate init` would write: "
                             f"{bad(own[which])}")
    return own, text


def parameters(text):
    return taken_apart(text)[0]


def normalise(text):
    """The scaffold's own text, if nothing but this project's own values was changed."""
    return taken_apart(text)[1]


def version(text):
    m = VERSION_LINE.match(text)
    return int(m.group(1)) if m else None


# Dotted words the scaffold's own files say that are no host: files, settings, calls.
SAYABLE = {
    "gate.yaml", "forge.py", "readme.md", "gate.result", "http.extraheader", "advice.detachedhead", "job.status",
    "urllib.error", "urllib.request", "os.environ", "sys.exit", "re.fullmatch", "json.dumps",
    "urllib.request.request", "urllib.request.urlopen", "urllib.error.httperror", "err.code", "r.status",
    "ran.group", "system.keychain", "os.path.getsize", "ssl.create_default_context",
    "trust.load_verify_locations", "err.__class__.__name__", "project.yml",
}
URLS = ()


def private(text, sayable=(), urls=()):
    """What TEXT holds that these files must not: a URL, a dotted address, a host or registry with a port, a
    home path, a host with its domain. SAYABLE and URLS are what it may name besides the scaffold's own."""
    for u in tuple(urls) + URLS + tuple(URLS_HERE):
        text = text.replace(u, "")
    low = re.sub(r"\$\{\{.*?\}\}", "", text).lower()
    found = []
    if "://" in low:
        found.append("a URL (://)")
    if re.search(r"(?<![\d.])\d{1,3}(\.\d{1,3}){3}(?![\d.])", low):
        found.append("a dotted address")
    found += [f"a host or registry with a port: {m}"
              for m in re.findall(r"(?<![\w.-])(?=[a-z0-9.-]*[a-z])[a-z0-9.-]+:\d{2,5}(?![\d:])", low)]
    found += [f"a home path: {m}" for m in re.findall(r"/(?:home|users)/[a-z0-9_.-]+", low)]
    allowed = SAYABLE | {w.lower() for w in set(sayable) | set(SAYABLE_HERE)}
    found += [f"a host with a domain? {m}" for m in
              re.findall(r"(?<![\w.-])[a-z0-9-]+(?:\.[a-z0-9-]+)+(?![\w-]|\.\w)", low)
              if m not in allowed and re.search("[a-z]", m)]
    return found


def dotted_words(text):
    """The dotted words of TEXT (a command, a path): what this project's own values make sayable."""
    return set(re.findall(r"[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)+", text))


def root():
    """The repository's root: the nearest folder above this file that holds the workflow."""
    here = os.path.dirname(os.path.abspath(__file__))
    while not os.path.isfile(os.path.join(here, WORKFLOW)):
        up = os.path.dirname(here)
        assert up != here, f"no {WORKFLOW} above {__file__}"
        here = up
    return here


def read(*parts):
    with open(os.path.join(root(), *parts), encoding="utf-8") as f:
        return f.read()


def test_the_workflow_is_the_scaffolds_text():
    text = read(WORKFLOW)
    assert version(text) == SCAFFOLD, (
        f"the workflow's first line names scaffold {version(text)} and this test holds {SCAFFOLD}: the two are "
        "written together by `forge.py gate init --mac`")
    assert text.split("\n")[2:3] == [MAC_LINE], (
        f"the workflow's third line is not `{MAC_LINE}`: this test holds the Mac scaffold's workflow, and no other")
    assert hashlib.sha256(normalise(text).encode()).hexdigest() == PINNED, (
        f"the workflow is not the sdlc gate scaffold's Mac text at version {SCAFFOLD}: something besides the "
        "default command, the test's path and the gate job's time limit was changed by hand. The steps are the "
        "scaffold's and are changed there first (`forge.py gate init --check` says the same)")


def test_this_projects_own_values_are_ones_gate_init_would_write():
    own = parameters(read(WORKFLOW))            # a ValueError says which value, and why
    assert bad_command(json.loads(own["command"])) is None


def test_nothing_private():
    text = read(WORKFLOW)
    own = parameters(text)
    # this project's own values are sayable: the words of its command and of this test's path
    words = dotted_words(json.loads(own["command"])) | dotted_words(own["test"]) | {os.path.basename(__file__)}
    files = {WORKFLOW: text}
    if os.path.isfile(os.path.join(root(), RUNBOOK)):
        files[RUNBOOK] = read(RUNBOOK)
    for name, body in files.items():
        found = private(body, sayable=words)
        assert not found, (
            f"{name} names something private, or a dotted word nobody has looked at yet: {found}. A word that is "
            "no host goes into SAYABLE_HERE in this file")
    for planted in ("buildhost.example", "10.1.2.3", "registry.example:8443/ci/x", "/home/someone/x", "x://y"):
        assert private(f"# see {planted} for it\n"), f"the check for private names misses {planted}"


TESTS = (test_the_workflow_is_the_scaffolds_text, test_this_projects_own_values_are_ones_gate_init_would_write,
         test_nothing_private)


def main():
    failed = 0
    for test in TESTS:
        try:
            test()
        except (AssertionError, ValueError, OSError) as e:
            failed += 1
            print(f"FAIL: {test.__name__}: {e}")
    print(f"test_gate: {len(TESTS) - failed} of {len(TESTS)} passed (sdlc gate scaffold {SCAFFOLD})")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
