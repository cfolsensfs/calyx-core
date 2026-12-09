# Calyx record

Product branches get merged or dropped. Calyx memory that lives only on the branch that happened to be checked out disappears with it.

`calyx/record` is a branch in the same repository. It holds only:

- `.calyx/reasoning/` except `.calyx/reasoning/inbox/`
- `.calyx/decisions/`
- `.calyx/taxonomy/local-tags.yaml`

Inbox stubs and `local/chat-log/` stay off the record. The branch is not checked out to update it.

## Install

`calyx-setup-capture.sh` installs the copy:

- **post-commit** copies committed Calyx paths onto `calyx/record` after the inbox stub runs.
- **Cursor stop** copies those paths when they are still dirty.

The ref is created on the first copy. Protect it on the remote against force-push and deletion. Ordinary pushes still need to work, because the sweep publishes new commits to that branch.

```bash
bash .calyx/core/tooling/calyx-record.sh union <ref> [<ref>...]
```

New filenames are added. The same ADR path with different bytes is not overwritten. A note lands in `.calyx/reasoning/record-conflicts/` with both copies and status unresolved. The sweep chooses. The note is not a winner.

## What counts as current

`calyx_resolve.py` reads the status line and the Supersedes / Superseded-by lines. It does not read the Decision section.

Legal tokens are `proposed`, `ratified`, `superseded`, and `abandoned`. Anything else, including `accepted`, is illegal.

| Status line | Role |
| --- | --- |
| `ratified` | Current policy |
| `proposed` | Not current, including when it supersedes another ADR |
| `superseded` or `abandoned` | Historical, even if the Decision section still reads like policy |
| anything else | Illegal |

## Build journal

```bash
bash .calyx/core/tooling/calyx-journal.sh
```

The journal is the dated reasoning log. Each finished entry shows the verdicts, the ADR numbers named in Artifacts, and at most two outcome lines. A log with no options table is unfinished: the page names the path and does not paste the rest of the file. A 10th Man section inside the log is labeled a pointer, not a written pass. The sweep writes the same journal onto `calyx/record` when it runs.

Lines that contain a URL, an email address, or a credential word are omitted.

## Report card

```bash
bash .calyx/core/tooling/calyx-report.sh
```

One row per reasoning log and one row per ADR. A log row says whether the options table is present. An ADR row repeats the resolver: token, role, and how many days a proposed ADR has been open. The sweep gap and the 10th Man state sit above the rows. The card does not score people, and it does not copy Decision prose. The sweep writes `.calyx/reasoning/reports/report-card/latest.json` onto `calyx/record` when it runs.

## Dashboard

```bash
bash .calyx/core/tooling/calyx-dashboard.sh
```

One page for the same facts: record scope, current policy, 10th Man state, skipped Fridays, and each ADR's status token, supersedes, superseded-by, ratified date when the role is current, and open-action age when the role is proposed. Logs sit under their thread number. A lane label can appear on a log. Tags are not the index. A log with no options table stays unfinished, and its body stays off the page.

A month with no digest file is listed only when this source already has a monthly digest. The digest text is not copied. No pattern is recommended. The sweep writes `.calyx/reasoning/reports/dashboard/latest.json` onto `calyx/record` when it runs.

## Best practice

```bash
bash .calyx/core/tooling/calyx-best-practice.sh
```

The gate starts closed. Reasoning logs, ADR Decision sections, and monthly digests stay off this page. A pattern is listed only when a human has added `.calyx/reasoning/practices/<name>.md` with `- **Share:** org`. The page shows that path and the title. Opening the gate is that human mark. Org lift into `.calyx/org/` remains a separate human merge. The sweep writes `.calyx/reasoning/reports/best-practice/latest.json` onto `calyx/record` when it runs.

## UI pages

```bash
bash .calyx/core/tooling/calyx-ui.sh
```

Writes `.calyx/reasoning/reports/ui/index.html` at the git root of the project that pins Calyx. Running it inside this bundle does not open a record. The same file is on `calyx/record`. Three sections: Operating, Learned, and Best practice. Table cells render bold, inline code, and links. The rest of the page stays plain text. Operating is the sweep and the artifact counts. Learned is the journal. Best practice renders “The gate is closed. No pattern is recommended.” until `gate` is `open`, and then only each pattern’s title and path. The file ships in this bundle and is written onto `calyx/record` by the sweep. It does not call the network.

## One commit for a full report run

Each report script still writes its own commit when you run it alone, and skips the commit when the tree would not change. To refresh the journal, report card, dashboard, best-practice page, UI, and sweep together:

```bash
bash .calyx/core/tooling/calyx-publish-reports.sh --now 2026-07-03
```

That stages every page and adds one `calyx: reports` commit. A second run with the same inputs adds nothing. Set `CALYX_RECORD_BATCH_DIR` only if you are calling the scripts yourself and will `flush-batch` once at the end.

## Catch-up sweep

```bash
bash .calyx/core/tooling/calyx-record-sweep.sh
```

The sweep reads `calyx/record` when that ref has memory. Otherwise it reads the checkout and the report says so. It writes `.calyx/reasoning/reports/sweep/<YYYY-MM-DD>/` back onto the record.

A Friday with no sweep file is a gap. When the gap is more than 14 days, one file names the skipped Fridays. Re-running the same day with the same findings does not add a commit.

The report also lists:

- current policy, proposed, historical, and illegal ADR tokens
- reasoning logs with no options table (unfinished journals)
- 10th Man as not triggered, triggered and unwritten, or written with a path

A pre-mortem paragraph inside a feature log is not a written pass. Inbox emptiness is not a health signal.

`templates/app-scaffold/github-workflows-calyx-record.yml` runs that command on Fridays, and again on a push to `calyx/record` when the latest sweep is older than seven days. The workflow checks out the default branch, because `calyx/record` does not contain the script.

The checkout sweep in [eow-governance.md](eow-governance.md) is a different report. It does not see memory that lives only on another branch.

## Related

- [automation.md](automation.md)
- [eow-governance.md](eow-governance.md)
- [philosophy.md](philosophy.md) — artifact-level signals, no scoring of people
