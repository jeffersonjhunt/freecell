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
  the owner's rules for Apple work, the content rules and the issue templates.
- **Left out:** Solitaire's gate, which runs through the Mac build host (FreeCell's is a job on the Mac runner,
  issue 9); Solitaire's store listing (`docs/app-store/listing.json`), its release notes and its 1.1 plan,
  removed at the rename (FreeCell's listing is F7's to write); Klondike's rules and its points (FreeCell ranks
  wins by time, then moves); Solitaire's stage (it is published and only extended; FreeCell 1.0 is not, and may
  still change).

## Where things are

- **The forge is `origin`,** and the system of record. The machine's environment sheet (`setup.py arrive` prints it)
  has its address, the two agents' accounts, the Mac runner and the Mac build host. This file names none of them.
- **Building and testing are jobs on the fleet's Mac runner** (the label `mac`, two lanes). The agent works in its
  container, this clone and its worktrees, and cannot run Xcode there. A job is started with the sdlc skill's
  `forge.py gate start` on a pushed commit and runs in a macOS guest that is made for it and deleted after it: no
  signing identity, no Apple account, nothing kept from an earlier run. `tools/gate/README.md` is the runbook.
- **Two kinds of work are not done on the runner:** signed work (a build for a device, an archive, an export, an
  upload), and work whose output must be kept (a profile's trace, `make run`): a guest is deleted after its job
  and the workflow keeps no files. Both go through the **apple-xcodebuild skill**'s `xc-remote.py -- CMD` on the
  Mac build host, and only on the owner's word. Nothing is edited or committed on that Mac. The skill says the
  rest.
- **Toolchain:** Xcode 16 or later, Swift 6. The Xcode project is generated from `project.yml` by the XcodeGen
  pinned in `.xcodegen-version`, and is not committed: change `project.yml`, never the project.
- **Tools:** `tools/xcodegen` (runs the pinned XcodeGen: the one on the `PATH` when it is that version, else its
  own build), `tools/gate/` (the gate's runbook), `tools/check-release.sh` (checks exported packages
  before upload), `tools/asc.py` (App Store Connect: builds, listing, Game Center, submit), `tools/make-icon.swift`.
- **Solitaire is read, never changed from here.** A fix both apps need is an issue in each repository.

## Build, test and the gate

`make help` lists every target. What an agent runs:

| when | command | what it runs |
|---|---|---|
| the gate, once, at a branch's end | `forge.py gate start freecell --ref <branch> --sha "$(git rev-parse HEAD)"`, then `forge.py gate wait freecell <run> --limit 900` | `make test` in a new guest: generates the project, then the tools' checks (`Tests/tools/test_asc.py`, no network, and `Tests/tools/test_gate.py`, which holds the gate's workflow to its scaffold), the engine's tests (`swift test` in `Packages/FreeCellEngine`) and the app's unit tests (`FreeCellTests`, in the Mac app) |
| the gate with words for `make` | the same `gate start` with `--args '<words>'` | `make test <words>`: `make` takes `NAME=value` words. Still a gate run: it marks the commit, and the mark's description carries the words. It is not narrower: the Makefile has no variable that narrows `make test`, which always runs all four steps, so today there is no narrower gate run |
| while building, a narrower run or any other command | the same `gate start` with `--cmd '<command>'` | that command in a new guest. A try: it marks nothing |

- **The gate runs on a pushed commit, and its record is the mark `gate` on that commit** (success or failure, with
  the run's number). The pull request quotes the run and its time. `gate start` prints the run; `gate wait` ends
  0 when it passed, 1 when it did not, 4 when the limit was reached and the run is still going, and 2 when the
  run's state is not known (the forge refused or was not reached, or has no such run). On 2 and on 4 nothing is
  cancelled: the run may still be going, so do not start another; read it again with `gate wait` or `gate show`.
  `gate show` reads a run's log. There is no fallback: when the runner is out of reach, the gate waits for it.
- **One run at a time on a branch.** A second run on the same branch waits for the first, and a run that is still
  waiting is cancelled when a newer one is started on that branch (seen on issue 9). Start the next run when the
  one before has started or ended.
- **The build in a guest is signed ad hoc, without the entitlements file.** A guest has no `.signid` and no
  `.devteam`, and for that case the Makefile leaves the file out, because an ad hoc build that carries the Game
  Center and iCloud entitlements does not launch. So that build has no Game Center and no iCloud, no gate run
  reaches them, and the unit tests do not need them: they give the score
  book no cloud store and keep Game Center switched off.
- **A job downloads nothing.** XcodeGen is in the runner's image at the pinned version, and the engine package has
  no dependencies. A change that adds a download to `make test` says so on its issue first.
- **The first gate took 1 minute** (issue 9, 2026-12-30: a cold build; about 20 seconds for the engine's tests and
  35 for the app's 145 unit tests, of which the tests themselves are 7). That is the budget's starting point. A
  run well past it is said to the owner.
- **`make uitest` is not part of the gate.** Tried once in a guest (issue 9): it builds and runs there, 22 of the 23 UI tests
  in about 5 and a half minutes of a 6 minute run (`testCardsFollowLargerText` is built for iOS only, so the Mac
  does not run it), and one of the 22 failed (`testNewGameAsksOnlyWhenAGameWouldBeLost`, not yet looked into). When a change touches the interface, run it as a try (`--cmd 'make uitest'`) and say the
  result; it does not mark the commit.
- **`xc-remote.py` is for signed work and for output that must be kept,** on the owner's word: device builds,
  archives and uploads; and profiling (`make profile-mac`, `make profile`), `make run` and anything else whose
  output must be kept, because a trace recorded in a guest is lost with the guest. It is not the gate and not a
  second way to run the tests.
- **Size the testing to the change** (house rules 1 to 3). Engine only: `swift test` in the package is enough
  while building, as a try (`--cmd 'swift test --package-path Packages/FreeCellEngine'`). A change to words or
  documents gets no gate.
- **Signing and release targets** (`archive`, `export`, `upload`, `testflight`; `install` and `profile` for a
  device) are run only when the owner asks for a release or a device build, on the Mac build host. Uploading is
  publishing.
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
