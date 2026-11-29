# Reference implementation

> **An illustration of the pattern, not production software.** It is a small demo on a fictional bakery
> ordering app, and it does not implement everything in [SPEC.md](../SPEC.md). It is not published as a
> package (no PyPI): install it from a clone, as below.

## The 60-second walkthrough

```bash
cd reference-implementation
pip install -e ".[test]"
python walkthrough.py
```

The walkthrough builds a throwaway git repository and plays one change through the whole cycle:

1. A builder adds a bulk discount (a model change and a data migration). **The gate refuses**: no record covers the files.
2. `ledger draft` drafts a record with a plain offline template. The builder edits it until it is true, then `ledger attest` signs it. **The gate still refuses**: not audited.
3. A different person runs `ledger audit`. The migration cannot be undone, so the policy also requires an independent stress test. The first attempt is **rejected**; the second, with the stress test, passes.
4. **The gate passes.**
5. Someone edits the model after the audit. **The gate refuses again**: the record and the code have drifted.

Captured output is in [`../docs/demo-output/`](../docs/demo-output/): [failing](../docs/demo-output/failing.txt),
[passing](../docs/demo-output/passing.txt), [full](../docs/demo-output/walkthrough.txt). The gate also runs
on pull requests to this repository through [`gate-demo.yml`](../.github/workflows/gate-demo.yml).

## The CLI

```text
ledger draft  --title "..." [--files a b ...] [--spec ID] [--kind full|light] [--complies-with ID ...]
ledger attest ID --by "Builder Name"
ledger audit  ID --auditor "Another Person" [--explain-back "..."] [--stress "..."] [--status pass|needs-changes]
ledger check  [--base main]        # the gate; exit code 1 on failure
```

Use `--root <folder>` to point at a project that has a `ledger.yml`.

## Records

Markdown with YAML front matter, readable by people and checkable by the gate. See
[`../examples/`](../examples/) and [`../templates/`](../templates/). "Edited by builder" is computed
from the text, not self-reported. The change hash is a hash of the covered files' contents.

A **light record** is for a change that makes no new decision. `ledger attest` also pins a hash of `GLOSSARY.md`, if the
project has one.

## Conformance rules

An accepted record can carry rules. The demo has one, in
[record 0100](demo-app/records/0100-keep-the-model-independent-of-the-view.md): the model must not import the view. The
gate reads rules from the base branch and runs them itself, without relying on the audit's result. It treats a rule it
can't check as broken, and refuses any change to the text, status or rules of an accepted record. There is one rule
type, `forbidden_import`, for static Python imports. Use a tool such as ArchUnit or dependency-cruiser for real projects.

## The policy file: `ledger.yml`

Maps paths to reversibility (easy / hard / cannot be undone) and reversibility to required checks. This
turns "irreversibility sets audit depth" into configuration. See [`demo-app/ledger.yml`](demo-app/ledger.yml).
The gate reads the policy from the **base branch**, so a record cannot claim a shallower level than the policy
requires, and a pull request cannot loosen its own gate.

## Drafting is a plain template

The Ledger drafts with an offline template, so the demo runs anywhere with no key and no network, and no AI is
involved. The template cannot know why a change was made, so it leaves TODOs that the builder must fill in. (The
spec allows any drafting method: SPEC 3.5.) If you add an "explain-back helper" that suggests questions to the
auditor, it SHOULD use a different model from the one that wrote the code, and a person still signs. No such
helper is included.

## Use the gate in CI

The gate ships as a reusable GitHub Action: [`../action.yml`](../action.yml). The README at the repository root
shows the workflow. Notes:

- The action fetches the base branch and the history it needs itself, so a plain `actions/checkout` works.
  `fetch-depth: 0` on checkout makes it a little faster.
- The `v0.1` tag doesn't include conformance, light records or glossary pinning. Until v0.2 is released, use a commit SHA
  or `@main` to try them.
- Run it on `pull_request` events, or set the `base` input.

## Tests

```bash
pytest        # 30 tests
```

They cover the policy, the hash, and the gate: missing record, unattested, unaudited, passing flow, drift,
auditing your own work, depth by reversibility, the policy being read from the base branch, a pull request that
tries to loosen its own gate, first adoption (no policy on the base branch yet), the zero-edit flag, the
computed "edited" flag, conformance (one passing case, and five ways to write the forbidden import), attempts to delete
or remove an accepted rule, light records and the pinned glossary.

## Limits (honest)

- **A "signature" is a typed name.** The demo does not verify who anyone is. A real setup ties attest and audit
  to verified accounts: pull request approvals by named people, branch protection, signed commits.
- The change hash covers whole files, not a diff.
- The gate freezes the text, status and rules of records already accepted on the base branch. It doesn't audit a **new**
  record that covers none of the changed files, so a pull request could add an unaudited rule. Use code owners or
  repository rules to protect `records/`.
- The demo can't supersede a record, so its rule can't be retired.
- The gate refuses a change whose record pins a glossary version other than the GLOSSARY.md being merged, so a version
  pinned mid-change is not lost to a squash merge. It refuses a change to GLOSSARY.md unless a full record lists each
  added or changed term (SPEC 10.4), and it warns when a record uses a term the glossary does not define (SPEC 6.6, a
  simple backtick-and-abbreviation lint). It does not confirm that an edit supersedes rather than rewrites an old
  entry, and because the demo policy ignores `.md` the glossary record itself is not audited by the gate.
- **The demo does not draft diagrams.** The Ledger drafts the record, links the spec and hashes the change. It does
  not propose diagram updates (SPEC 3.2b).
- It checks files in the repository. It cannot see operations, credentials or infrastructure.
- The package is about 550 lines including the CLI and comments, so it is small enough to read in one sitting.
