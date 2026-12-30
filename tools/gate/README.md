# The gate on the fleet's Mac runner: the runbook

This repository can run its gate as a job on the fleet's Mac runner: `make test` on a fresh clone of the
dispatched commit, in a macOS guest that is made for that one job and deleted after it. The files were written by
the sdlc skill's `forge.py gate init --mac` (gate scaffold 3).

**Until this repository's instructions file says its gate is on the runner, a run here is a try,** and the gate
is what that file names today. "Moving the gate of record", below, is how that changes.

Addresses and names are not written here: the fleet's environment sheet has them, and the Mac runner's own
runbook is in the forge repository.

## What is here

| File | What |
|---|---|
| `.gitea/workflows/gate.yaml` | the workflow: on request only, one job, no `uses:`, no container. The scaffold's Mac text; not edited by hand |
| `Tests/tools/test_gate.py` | holds the workflow to the scaffold's text, and the workflow and this page to naming no internal address. Run it with the project's other tests, or as a script (`python3 -I Tests/tools/test_gate.py`). The workflow's second line names it: if it moves, that line moves with it |
| this page | the project's own from the first day |

There is no Dockerfile, no builder image, no registry and no setting to make: the one secret the workflow reads
is the job's own token (`GITEA_TOKEN`), which the forge gives every job.

The job `gate`: a fresh clone of exactly the dispatched commit; the command, from the clone's root; and the mark
`gate` on the commit, only for the default command (with or without args, below) and only when it ran to its
end.

**As these files were written:** the gate job's time limit: 90 minutes. The workflow is what holds;
`forge.py gate init --check` reads it.

## When a project gates on the Mac

**When its gate's command needs Xcode:** an `xcodebuild` build or test, a simulator, XcodeGen. Everything else
gates on a build host, with `forge.py gate init` without `--mac`: the Mac has two lanes for all the Apple
projects, and a build host's job starts with its tools already in its image. One repository has one gate
workflow, so a project whose gate has a Linux part and an Apple part picks the Mac and runs both there, or
keeps one of them off the runner and says so in its instructions file.

## What the job runs in

- **A new guest for every job.** The label `mac` is the Mac runner's: whichever of its lanes is free takes the
  job; `--runner mac-1` or `--runner mac-2` names one. **Two jobs run at once; a third waits** for a lane, and
  that wait is before the job starts, so it is not inside the job's time limit.
- **The steps run in the guest itself,** as the guest's user in its desktop session: a simulator and a UI test
  have a screen. No container, and no Docker.
- **What the guest holds is the Mac image's:** macOS, Xcode with one iOS simulator runtime, XcodeGen, git,
  python3, zsh and Apple's old bash. The versions are the image's, and the forge repository's runbook for the
  Mac runner names them; a gate that needs to know prints them (`sw_vers`, `xcodebuild -version`).
- **Every run is a cold build.** The guest has none of this project's files, no DerivedData, no package cache
  and nothing of an earlier run. What the command downloads (Swift packages), it downloads in every run: pin
  it, and count its time.
- **A tool the image does not hold is not installed by the gate's command** as a habit: a need of every Apple
  project is asked of the Mac image (the forge repository), and one project's small tool is pinned and
  fetched by the command, checked by a checksum.

## What a Mac gate may not do: sign

**The guest has no signing identity, no provisioning profile and no secret, and none may be put there.** A job
guest is a new device to Apple at every run, so automatic signing would register a new Mac each time; and a
build that carries restricted entitlements (iCloud, Game Center, push) signed ad hoc does not launch.

So **the gate's command builds unsigned, with the restricted entitlements off, and with iCloud and Game Center
stubbed:**

- signing is off in the command, not in the project's shipping settings: for `xcodebuild`,
  `CODE_SIGNING_ALLOWED=NO` (with `CODE_SIGN_IDENTITY=` and `CODE_SIGNING_REQUIRED=NO` where a target asks),
  or a build configuration of the gate's own that has no entitlements file;
- the code that talks to iCloud and Game Center is behind a seam, and the gate's build and tests run against
  the stub. A test that needs the real service is not a gate test;
- **signed work is not the gate's:** an archive for distribution, a profile, an upload, a run on a device. It
  is done outside this runner, on the Mac that holds the identity, by the project's own release steps.

## The gate job's time limit

`forge.py gate init --mac --timeout MINUTES` sets the job's `timeout-minutes`: 90 by default (this repository:
90), 180 at most.

- There is no lock to wait for inside the job: the command has all of the minutes but the checkout's seconds.
- **The runner's own limit for a job is 3 hours** (its default), and it stops a job there whatever the workflow
  says. So more than 180 is refused.
- **A gate over 90 minutes is better split into runs by `--args`** than given more time: each run names its
  part, each marks the commit and says its words, and a failure costs one part. On the Mac each such run is a
  cold build of its own, and two run at once.

## The first run

1. **The files are on a branch and pushed.** A run reads the workflow from the dispatched ref, so the first run
   can be on the branch of the pull request that adds these files. This repository's instructions file needs
   `skill.min_version: 1.13.0` or later: an older sdlc skill reads this workflow as a hand-edited Linux one.
2. **Start it,** with the sdlc skill's `forge.py`, from a worktree at the commit to run:

       forge.py gate start <repository> --ref <branch> --sha "$(git rev-parse HEAD)"    # prints the run
       forge.py gate wait <repository> <run> --limit 1500        # 0 passed, 1 ended and did not pass, 4 still going
       forge.py gate show <repository> <run> --tail 80           # the run, its job and steps, the log's lines

   The job's log: `gate: <sha> checked out`, the command's output, `gate: exit <n>`, and in the last step
   `commit status '<state>' posted`.
3. `forge.py gate start ... --runner mac-2` names a lane; `--cmd '<another command>'` is a try: it runs, and
   posts no mark.

## Naming what a run tests

**Whoever starts a run picks what it tests, as at a desk, and passes it:**

    forge.py gate start <repository> --ref <branch> --sha "$(git rev-parse HEAD)" --args '<words>'

- The words are put after the default command: the job runs `make test <words>`. It is still a gate
  run: it marks the commit, and the mark's description ends in `, args: <words>` (cut to 140 characters in
  all). `gate show` and `gate wait` give the words as `args`.
- With no `--args` the command decides by itself: normally, everything.
- **The job cannot work out "what changed", and need not.** Its clone is one commit: no history, no
  `origin/main`, no other branch. Work that out in your worktree, and pass the result.
- The words are letters, digits, `. _ - / , = : +` and spaces. Anything else is refused, by `gate start` before
  the dispatch and again by the job: nothing runs, and there is no mark. `--args` with `--cmd` is refused the
  same way.

## Moving the gate of record

A project's gate is what its instructions file says it is. Moving it here is the owner's decision, and one pull
request:

1. **Three green runs beside the old gate.** On three commits, run the gate the instructions file names today
   and a run here (the default command, no `--cmd`). Each pair agrees: the same result, and when one fails, the
   same step. Write the three runs' numbers, commits and times on the issue.
2. **The instructions file names the Mac runner as the gate of record,** with how a run is started and followed
   (`forge.py gate start` and `gate wait`, and their exit codes), that the mark `gate` on the commit is the
   record, and what stays off it: everything signed. There is no fallback: when the Mac runner is out of
   reach, the gate waits for it.
3. **Both in the same pull request,** with the three runs quoted. The owner's merge is the decision.

**The way back** is the same line changed back to the earlier gate, by a pull request.

## Keeping it level with the scaffold

`forge.py gate init --check`, in this repository, compares the workflow and its test with the installed sdlc
skill's Mac scaffold and changes nothing: current (exit 0), behind (exit 1: a newer scaffold is installed), or
hand-edited (exit 3). This project's own values are the default command, the test's path and the gate job's
time limit. The workflow's steps are the scaffold's; a change arrives here as a new scaffold version, by a pull
request that replaces the workflow and the test. This page is the project's own.

**Moving to a newer scaffold** (`behind`): `gate init` never overwrites, so the two files are written in an
empty scratch repository and copied over. `--check` prints the `gate init --mac` line with this repository's
values:

    d=$(mktemp -d) && git init -q "$d" && (cd "$d" && <that line>)
    cp "$d/.gitea/workflows/gate.yaml" .gitea/workflows/gate.yaml && cp "$d/Tests/tools/test_gate.py" Tests/tools/test_gate.py
    git diff Tests/tools/test_gate.py      # put the lines of "this project's own" back, then: forge.py gate init --check

## Undoing it

1. the instructions file's gate line goes back to the earlier gate (the owner's decision);
2. cancel any run (`forge.py gate cancel <repository> <run>`);
3. remove the workflow, its test and this page by a pull request. Nothing of this workflow is on the Mac: a
   job's guest is deleted when the job ends.
