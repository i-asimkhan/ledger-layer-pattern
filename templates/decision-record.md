---
# This is the real record format the `ledger` CLI reads and writes: Markdown with YAML front matter.
# Fictional placeholder values only. Keep the record to about a page.
# This is a FULL record, for a change that makes a new decision. If it makes none, use light-record.md.
# Once an audit passes, the decision text below is frozen (SPEC 2.5): audit results are appended, and a later
# decision supersedes this one with a new record. It is not edited.
id: "0000"
kind: full                  # full | light. The builder declares it; the auditor confirms it (SPEC 2.8)
title: Short title of the decision
status: proposed            # proposed | attested | accepted (after a passing audit); later: superseded
covers:                     # the files this record is about
  - path/to/file.py
complies_with: []           # ids of the accepted records this change also follows
spec: STORY-0             # link or id of the spec or story
reversibility: easy         # easy | hard | cannot_undo  (the policy decides; this sets how deep the audit goes)
change_hash: sha256:...     # computed by the tool: a hash of the covered files' contents (line endings normalised)
glossary_hash: sha256:...   # set by `ledger attest`: a hash of GLOSSARY.md (null if there is no glossary) (SPEC 10.6)
terms_introduced: []        # glossary terms this record adds or changes. GLOSSARY.md must then be in `covers`
conformance_rules: []       # rules the gate enforces once this record is accepted and merged (SPEC 5.6), for example:
                            # - {id: orders-not-billing, type: forbidden_import, paths: "orders/**", module: billing}
drafted_by: template        # how the draft was made (template or a provider name)
draft_body_hash: sha256:... # computed by the tool, so "edited by builder" cannot be self-reported
attested_by: null           # the builder's name, set by `ledger attest`
attested_at: null
edited_by_builder: null     # computed: did the builder change the drafted text? false is flagged
audit:
  auditor: null             # a different person from the builder
  date: null
  status: pending           # pending | pass | needs-changes
  checks:                   # filled by `ledger audit`
    consistency: {}         # done: true, result: pass | fail
    conformance: {}         # done: true, result: pass | fail (the gate checks this again itself)
    explain_back: {}        # done: true, note: "what the builder explained, in their own words"
    stress: {}              # done: true, note: "what was run, and the result"
---
# Short title of the decision

## Context

What forces are at play? What problem is this change solving?

## Decision

What was decided, in plain words.

## Alternatives considered

The serious alternatives, with their pros and cons.

## Consequences

What becomes easier or harder, and what could go wrong.
