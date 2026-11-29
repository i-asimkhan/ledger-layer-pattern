# Changelog

All notable changes to this project are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/): new work lands under **Unreleased**, and on each tag that
section is renamed to the version and date. The GitHub release notes for a version are this file's section for it.

## [Unreleased]

Nothing yet.

## [0.2] - 2026-11-29

These changes come from the [r/softwarearchitecture discussion](https://www.reddit.com/r/softwarearchitecture/s/NJUTSfpb6P) (Nov 2026), where readers found real gaps in
v0.1. Thank you. The core has not changed: the Ledger layer creates the evidence, audit gives it meaning, and a person
signs.

### The gaps

- A matching hash shows that a record describes the code. It does not show that the code obeys earlier decisions.
- Not every change makes a new decision, so a full record for each one becomes documentation debt.
- Shorthand can lose its meaning, and stored records can amplify the misreading. A glossary can drift too.
- Who decided and why (provenance) is a separate question from whether the code obeys the decision (conformance).

### Added

- **Full and light records** (SPEC 2.6 to 2.8).
- **Conformance**, the fourth audit check. Accepted decisions can carry rules, which the gate reads from the base
  branch (SPEC 5.6 to 5.8 and 6.4 to 6.6).
- **A glossary**, pinned by each record, with rules to protect it (SPEC section 10).
- **Open items** (SPEC section 11). These changes reduce drift; they do not prove that meaning is preserved.
- `GLOSSARY.md`, a light record template and new FAQ answers.
- Glossary guards in the gate: a change to `GLOSSARY.md` is refused unless a full record lists each added or changed
  term (10.4), and a record using terms the glossary does not define is flagged (6.6).
- Reference implementation: light records, glossary pinning, and one type of conformance rule with an example.

### Changed

- The gate must refuse changes to the frozen content of accepted records. Otherwise one change could remove a rule
  and a later one could break it.
- SPEC section 9 is now "Implementations", because "conformance" now means the audit check.

### Considered, not adopted

- Storing records as embeddings. A person signs each record, so records stay readable. Embeddings may be used as a
  search index.

### Moving from v0.1

- Records accepted under v0.1 stay valid and count as full records. Don't edit them to add the new fields.

## [0.1] - 2026-11-22

First public proposal: the Ledger layer, attestation, the gate, three audit checks, and audit depth set by how hard a
change is to undo.

[Unreleased]: https://github.com/i-asimkhan/ledger-layer-pattern/compare/v0.2...HEAD
[0.2]: https://github.com/i-asimkhan/ledger-layer-pattern/compare/v0.1...v0.2
[0.1]: https://github.com/i-asimkhan/ledger-layer-pattern/releases/tag/v0.1
