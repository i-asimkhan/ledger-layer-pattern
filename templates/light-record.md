---
# A LIGHT record, for a change that makes no new decision (SPEC 2.7). It is still attested and audited.
# If the change makes a new decision, use decision-record.md instead. Otherwise the audit fails (SPEC 5.7).
# Fictional placeholder values only. `ledger draft --kind light --complies-with 0100` writes this format.
id: "0000"
kind: light
title: Short title of the change
status: proposed
covers:
  - path/to/file.py
complies_with: ["0100"]     # accepted records this change follows. [] if none applies; the auditor confirms
spec: null
reversibility: easy         # a light record can still be hard or cannot_undo. The audit depth follows this level
change_hash: sha256:...
glossary_hash: sha256:...   # null if there is no glossary
terms_introduced: []        # must stay empty in a light record
conformance_rules: []       # must stay empty in a light record
drafted_by: template
draft_body_hash: sha256:...
attested_by: null
attested_at: null
edited_by_builder: null
audit:
  auditor: null
  date: null
  status: pending
  checks: {}                # consistency and conformance always; explain_back and stress if the level needs them
---
# Short title of the change

One line on what changed, and why it makes no new decision.
