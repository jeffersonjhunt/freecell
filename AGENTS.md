# One Off FreeCell: working here

## What this is

FreeCell for Mac, iPhone and iPad: one SwiftUI app (`Sources/FreeCell`), one rules engine
(`Packages/FreeCellEngine`, pure Swift), one adaptive board. No ads, no purchases, no accounts, no network code of
its own. It began as a copy of One Off Solitaire 1.1 and shares its app shell, card styles, dialogs, win
animations, scores and release tooling. Bundle id `com.oneoffendeavors.freecell`.

- **Done** is One Off FreeCell 1.0 on the App Store, with the features Solitaire 1.1 has ([spec.md](spec.md),
  Decisions), used by the owner from TestFlight first.
- **Out of scope:** what [spec.md](spec.md) rules out (ads, purchases, accounts, analytics, hints or a solver).
- **Stage:** not released. `project.yml` says version 1.0 and nothing is tagged. A TestFlight build has gone to
  testers (below); the branch it came from is now merged.
- **Source of truth:** [spec.md](spec.md); its Decisions table overrides the text above it.

## How work is run, and how it reaches the owner

The lifecycle is the **sdlc skill**, with these settings:

<!-- sdlc:begin -->
skill.min_version: 1.13.0
tracker: gitea
setup.roles: coordinated
roles.coordinator: claude-coord
roles.builder: claude-builder
setup.model: solitaire
milestone.current: 1.0
setup.accepted: 2026-12-26
<!-- sdlc:end -->

- **Coordinated.** The coordinator (`claude-coord`) plans, files and tracks issues, briefs builders, checks their
  work and opens the pull requests. Builders (`claude-builder`) build, and commit under that name. **The owner
  merges**; a merge is the acceptance of a pull request.
- **An issue for each unit of work,** in this repository, from the templates in `.gitea/ISSUE_TEMPLATE/`. The
  owner's decisions are quoted on the issue, with the date. A branch names its issue (`feat/12-short-name`) and its
  pull request says `Closes #12`.
- **A worktree for each branch,** in the agent's container, beside the clone: `freecell.worktrees/<branch>`. The
  main clone stays on `main` and is never worked in.
- **How a build reaches the owner:** TestFlight. The owner installs builds on their own devices from there (decided
  2026-09-30, for Solitaire), so a direct install on a device is not a step unless they ask. The notes testers
  read are kept as posted, one file a build: `docs/testflight/whats-new-<build>.txt`.

### Where it stands: the plan for 1.0

One milestone, **1.0**. The units were agreed with the owner in chat on 2026-10-20, before this repository had a
tracker; this list is that plan and what the repository shows of it. From here on a unit is an issue.

| unit | what | where it is |
|---|---|---|
| F0 | setup: the copy of Solitaire 1.1, renamed | on `main` |
| F1 | the spec, from the approved mockups | on `main` (the mockups are not in the repository) |
| F2 | the engine | on `main` (pull request 4, 2026-12-26) |
| F3 | the board | on `main` (pull request 4, 2026-12-26) |
| F3b | Relaxed, and saying why a run will not move (added 2026-10-22, from a tester's report) | on `main` (pull request 4, 2026-12-26) |
| F4 | the app | partly on `main`: the whole app (`Sources/FreeCell`) runs on the new engine, with its dialogs, settings, help, save file and its unit and UI tests; the owner says what is left |
| F5 | scores | partly on `main`: the Top 10 ranks by time, then moves, then the earlier win, and syncs with the wins count through iCloud's key-value store; a win is sent to one of four Game Center boards (`.fastest…`); both entitlements are in `Config/FreeCell.entitlements`. `tools/asc.py gamecenter` names the same four boards, as a time in seconds, lowest first (issue 6); whether they exist in App Store Connect is not established, and the testers' notes say the leaderboards are not set up; the owner says what is left |
| F6 | release preparation | not started |
| F7 | the store | not started |

- **`main` plays FreeCell.** Until pull request 4 (issue 3) it was Klondike under FreeCell's name: the rename,
  FreeCell's spec, and Solitaire's code and tests. The owner merged that pull request on 2026-12-26.
- **The three branches were one line,** each on top of the one before, with `feat/f3b-relaxed` the tip: four
  commits, the last of them the notes for TestFlight build 202610230258 of 1.0. All four are on `main`.
  `feat/f2-engine` and `feat/f3-board` are still on the forge, merged; `feat/f3b-relaxed` is not listed there.

### What is copied from the model, solitaire

- **Copied:** the code itself (a copy of Solitaire at its 1.1 release, then renamed), the Makefile and its
  targets, `tools/`, the XcodeGen pin, the layout of the tests, signing from gitignored files; and from Solitaire's
  setup: this file's shape, tracking by issues in the repository's own tracker, the two roles and their accounts,
  the gate, the owner's rules for Apple work, the content rules and the issue templates.
- **Left out:** Solitaire's store listing (`docs/app-store/listing.json`), its release notes and its 1.1 plan,
  removed at the rename (FreeCell's listing is F7's to write); Klondike's rules and its points (FreeCell ranks
  wins by time, then moves); Solitaire's stage (it is published and only extended; FreeCell 1.0 is not, and may
  still change).

## Where things are

- **The forge is `origin`,** and the system of record. The machine's environment sheet (`setup.py arrive` prints it)
  has its address, the two agents' accounts and the Mac build host. This file names none of them.
- **The Mac build host does all building, testing and signing.** The agent works in its container: this clone and
  its worktrees. Every command on the Mac goes through the **apple-xcodebuild skill**'s `xc-remote.py -- CMD`,
  which takes the worktree's exact state to the Mac by git, checks it out there beside the owner's clone and runs
  `CMD` under the Mac's one lock. Nothing is edited or committed on the Mac. The skill says the rest.
- **Toolchain:** Xcode 16 or later, Swift 6. The Xcode project is generated from `project.yml` by the XcodeGen
  pinned in `.xcodegen-version`, and is not committed: change `project.yml`, never the project.
- **Tools:** `tools/xcodegen` (runs the pinned XcodeGen), `tools/check-release.sh` (checks exported packages
  before upload), `tools/asc.py` (App Store Connect: builds, listing, Game Center, submit), `tools/make-icon.swift`.
- **Solitaire is read, never changed from here.** A fix both apps need is an issue in each repository.

## Build, test and the gate

`make help` lists every target. What an agent runs:

| when | command | what it runs |
|---|---|---|
| the gate, once, at a branch's end | `xc-remote.py --committed -- make test` | generates the project, then the tools' checks (`Tests/tools/test_asc.py`, no network), the engine's tests (`swift test` in `Packages/FreeCellEngine`) and the app's unit tests (`FreeCellTests`, on the Mac) |
| when the change touches the interface | `xc-remote.py --committed -- make uitest` | the UI tests (`FreeCellUITests`) in the running Mac app |
| while building | `xc-remote.py -- make test`, or a narrower command | the same, on work not yet committed |

- **The gate runs on a pushed commit** (`--committed`), and its result is quoted in the pull request.
- **`make uitest` needs the Mac idle:** macOS will not bring the app to the front while someone is using the Mac,
  and the tests then fail. Ask the owner before running it.
- **Not timed yet.** Write the first gate's time here, and the UI tests' time beside it; they are the budget's
  starting point. A run well past them is said to the owner.
- **Size the testing to the change** (house rules 1 to 3). Engine only: `swift test` in the package is enough
  while building. A change to words or documents gets no gate.
- **Signing and release targets** (`archive`, `export`, `upload`, `testflight`; `install` and `profile` for a
  device) are run only when the owner asks for a release or a device build. Uploading is publishing.
- **On any test failure: stop,** write down what failed and the one fix you propose, and ask before changing code
  or tests (house rule 8).

## The owner's standing rules for Apple work

Given while Solitaire was built; they hold here.

- **Everything the owner runs on the Mac is a `make` target.** The owner does not open Xcode, so never propose a
  step in its windows. The owner, 2026-09-28: "I dont start xcode, the build needs to happen via make when I run it
  on the Mac".
- **Leave nothing on the Mac's screen:** no window, dialog or app. Profile with `OPEN=no` (the trace is saved, not
  opened), prefer checks that open nothing, and stop what you launch (`make stop`). The owner, 2026-09-28, after a
  trace was opened and closed for them: "so when you run the profiler I have to click save on the dialog that pops
  up".
- **One signer for the Mac app on a given Mac:** whatever that Mac's settings give (its gitignored `.devteam` or
  `.signid`, which the skill carries from the owner's clone into the worktree; with none, ad-hoc). Never change it
  by `DEV_TEAM=` or `SIGN_ID=` on the command line, or by the skill's signer-change override, without the owner's
  word: macOS then asks on the Mac's screen and test runs hang until someone clicks (2026-10-01). Do not install
  or open a TestFlight or App Store copy of the app on the build host.
- **Bundle ids are under `com.oneoffendeavors`.**
- **On the Mac, repositories live under `Source/Edda`,** and commands name the full path, not `~/`. The owner,
  2026-09-29: "make sure you use ~/Source/Edda and the prefix path, you have a tendancy to use ~/ which is annoying
  and doesnt follow everything else I do."

## Content

- **This repository is public on the forge and may be published elsewhere again,** so nothing private goes in its
  files: no host names, no home paths, no team ids, no key ids, no credentials, and no link to the forge (house
  rules 33 and 34). Name an issue or a pull request; do not link it.
- **Signing settings stay out of git.** The Makefile reads the team, the signing identity and the device from
  gitignored files (`.devteam`, `.signid`, `.device`), and the App Store Connect key from a file on the Mac,
  outside the repository.
- **Every pull request corrects the documents its change made untrue** (the README, the spec, this file), and
  says what it checked (house rule 38).
