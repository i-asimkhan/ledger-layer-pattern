# Glossary

This file defines the terms used in this pattern. [SPEC.md](SPEC.md) section 10 explains how a project's own glossary
works. Each term uses the fields a project would use.

**To add a term:** write a full record that covers this file. Define the term in plain words or with terms already
defined here, then have the record attested and audited.
**To change a term:** don't edit its entry. Add a new version that supersedes it, with its own full record, and keep
the old entry.

These starter terms came with v0.2 of the spec, not from an audited record, so `introduced_by` says "SPEC v0.2
(starter)". In your own project, use a record id.

## record

- **term:** record
- **version:** 1
- **definition:** a text file, kept with the code, that explains a change and carries the evidence for it.
- **supersedes:** none
- **related:** full record, light record
- **context:** the whole pattern
- **introduced_by:** SPEC v0.2 (starter)

## full record

- **term:** full record
- **version:** 1
- **definition:** a record for a change that makes a new decision. It gives the context, the decision, the alternatives and the consequences.
- **supersedes:** none
- **related:** record, light record
- **context:** the whole pattern
- **introduced_by:** SPEC v0.2 (starter)

## light record

- **term:** light record
- **version:** 1
- **definition:** a shorter record for a change that makes no new decision. It lists the accepted records the change follows.
- **supersedes:** none
- **related:** record, full record
- **context:** the whole pattern
- **introduced_by:** SPEC v0.2 (starter)

## attest

- **term:** attest
- **version:** 1
- **definition:** to read a record, correct it and sign it, as the person responsible for the change.
- **supersedes:** none
- **related:** record, audit
- **context:** the whole pattern
- **introduced_by:** SPEC v0.2 (starter)

## audit

- **term:** audit
- **version:** 1
- **definition:** a check of a record against the work, done by someone who did not build that work.
- **supersedes:** none
- **related:** record, attest
- **context:** the whole pattern
- **introduced_by:** SPEC v0.2 (starter)

## conformance rule

- **term:** conformance rule
- **version:** 1
- **definition:** a rule, taken from an accepted decision, that software can check against the code.
- **supersedes:** none
- **related:** full record, audit
- **context:** the whole pattern
- **introduced_by:** SPEC v0.2 (starter)

## reversibility

- **term:** reversibility
- **version:** 1
- **definition:** how hard a change is to undo: easy, hard, or cannot be undone.
- **supersedes:** none
- **related:** audit
- **context:** the whole pattern
- **introduced_by:** SPEC v0.2 (starter)

## semantic reproducibility

- **term:** semantic reproducibility
- **version:** 1
- **definition:** being able to work out later what a record meant, without the conversation or session that produced it.
- **supersedes:** none
- **related:** record
- **context:** the whole pattern
- **introduced_by:** SPEC v0.2 (starter)
