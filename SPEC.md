# The Ledger layer and audit layer: specification

**Version 0.2 (draft).** This is a proposal. It is not a standard issued by any body. Changes since v0.1 are in
[CHANGELOG.md](CHANGELOG.md).

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be read as described in
[RFC 2119](https://www.rfc-editor.org/rfc/rfc2119).

## 1. Terms

- **Change:** a set of modifications to files in a repository, proposed for merge.
- **Record:** a text document that explains a change and carries its evidence (section 2).
- **Builder:** the named person responsible for a change. Builders use whatever tools they like.
- **Auditor:** a named person, other than the builder, who checks the record against the work.
- **Ledger layer:** the layer of the architecture that runs beside every layer that implements behaviour. It drafts
  the record, proposes the diagram update, links the spec or story, and hashes the change (section 3). "Ledger"
  means a record of decisions. It does not mean a blockchain.
- **Gate:** the automated check that decides whether a change may merge.
- **Reversibility:** how hard a change is to undo: *easy*, *hard*, or *cannot be undone*.
- **Full record:** a record of a change that makes a new decision (2.6).
- **Light record:** a shorter record of a change that makes no new decision (2.7).
- **Decision provenance:** who decided something, and why. The record holds it.
- **Decision conformance:** whether the code obeys decisions that were already accepted. Conformance rules check it.
- **Conformance rule:** a machine-checkable constraint derived from an accepted decision (5.6).
- **Glossary:** the file that defines a project's terms (section 10).
- **Semantic reproducibility:** "the ability to reconstruct the intended meaning of a persistent artifact
  independently of the transient context in which it was produced" (from the r/softwarearchitecture discussion,
  Nov 2026).
- **Semantic lineage:** the recorded history and relations of a glossary term (10.8).

## 2. The record

2.1 A record MUST be a text file stored in the same repository as the code it covers.

2.2 A record MUST have a unique identifier, MUST list the files it covers, and MUST carry a **change
hash** computed over the content of those files.

2.3 A **full record** MUST contain the context, the decision, the alternatives considered, and the consequences.
A light record does not need them (2.7).

2.4 A record SHOULD link the specification or story the change belongs to, and SHOULD state the
reversibility of the change.

2.5 Once an audit has passed, the decision text of a record (context, decision, alternatives, consequences) is
**frozen** and MUST NOT be changed. Audit results are appended to the record. A later decision SHOULD supersede
it with a new record that links to it. This follows the practice for architecture decision records (Nygard;
described by Fowler: an accepted record is superseded, not edited). Implementations MAY enforce it with
repository rules such as code owners. A record's accepted conformance rules (5.6) are frozen in the same way.

### Full and light records

2.6 A change that **makes a new decision** MUST carry a full record.

2.7 A change that makes **no new decision** MAY carry a **light record**: an identifier, the covered files, the
change hash, the attestation, and `complies_with`, the list of accepted records it follows. It is still audited. It
MAY include a one-line summary. `complies_with` MAY be empty when no accepted record applies (for example, a
spelling fix). A light record MUST NOT introduce a glossary term or a conformance rule.

2.8 The builder declares the kind of record, and the auditor confirms it (5.7). A record that does not state its
kind is a full record.

## 3. The Ledger layer

3.1 The **Ledger layer** is a layer of the system's architecture that runs *beside* the layers that implement
behaviour (Model, View and Controller; MVVM; MVP; hexagonal; or any other pattern), not inside them. It does not
change what the application does. It watches changes and produces the evidence for them.

3.2 For every change that needs a record, the Ledger layer SHOULD:

- (a) draft the record (section 2);
- (b) propose an update to each architecture diagram the change affects;
- (c) link the specification or story the change belongs to;
- (d) compute the change hash.

3.3 A drafted record MUST state how it was drafted (for example, the name of the template or provider).

3.4 The Ledger layer MUST NOT attest or audit a record. Those are human acts.

3.5 The Ledger layer MAY use any drafting method, including a plain offline template. This specification does
not depend on any particular tool or model.

## 4. Attestation

4.1 A named builder MUST attest every record. By attesting, the builder takes ownership of its content.

4.2 The record MUST show whether the builder edited the drafted text. Implementations SHOULD compute this
and SHOULD NOT rely on the builder to report it.

4.3 Implementations SHOULD flag a record that was attested with zero edits to a drafted text, and MAY
treat it as a failure.

4.4 This specification does not prescribe how a person's identity is established. The reference
implementation records a **typed name**, which anyone can type, so it proves nothing about who signed.
Real use SHOULD tie attestation and audit to an authenticated identity (for example signed commits, or
pull request approvals by named accounts).

## 5. Audit

5.1 The auditor MUST be a different person from the builder. **Nobody audits their own work.**

5.2 The audit MUST include the **consistency** check (the change hash in the record matches the code) and the
**conformance** check (5.6). Both MAY be automated.

5.3 The auditor MUST perform the **comprehension** check (explain-back) and the **behaviour** check
(independent stress and adversarial testing) at the depth the policy requires (section 7).

5.4 The audit result MUST be recorded in the record, with the auditor's identity, the date, the result of
each check and a short note for the comprehension and behaviour checks.

5.5 Consistency and conformance are required for every change. Under the default policy (7.3), the explain-back is
**required** for every *hard* and every *cannot be undone* change, and the stress test is required for every change
that cannot be undone. For *easy* changes the explain-back is not required, and an organisation MAY run it on a
sample. Changes to the glossary always need an explain-back (10.5).

5.6 **Decision conformance.** A matching hash shows that a record describes the code. It does not show that the code
obeys decisions already accepted: a change could add a forbidden dependency, describe it accurately, and still pass
the consistency check. So an accepted record MAY carry **conformance rules**, for example "module `orders` must not
import from `billing`". This is the practice of architecture fitness functions (Ford, Parsons, Kua and Sadalage,
*Building Evolutionary Architectures*). Tools such as ArchUnit and dependency-cruiser can implement such rules.
Adding, changing or removing a rule is itself a decision, so it needs a full record. Not every decision can be
written as a rule; the rest depend on the human checks.

5.7 The auditor MUST confirm the record's kind. A light record for a change that makes a new decision MUST fail the
audit. A passing audit means that the auditor confirmed the kind.

5.8 **Provenance and conformance are separate concerns that work together.** The record shows who decided and why.
The rules check whether the code obeys what was accepted. Neither replaces the other.

## 6. The gate

6.1 The gate MUST refuse a change when any file in it needs a record and any of the following is true:

- (a) no record covers the file;
- (b) the record has not been attested;
- (c) the audit has not passed;
- (d) the auditor is the builder;
- (e) a check that the policy requires for this change is missing;
- (f) the change hash in the record no longer matches the code;
- (g) the record is light, but introduces a glossary term or a conformance rule;
- (h) `complies_with` names a record that is not accepted on the base branch.

The gate MUST also refuse a change that breaks a conformance rule (6.4), or that alters or removes the frozen
content of an accepted record (2.5). A rule that cannot be evaluated counts as broken.

6.2 The gate MUST evaluate required checks against the **base branch's policy**: not the level the record
claims for itself, and not a policy file inside the change under test (or another source that the change
cannot modify). Otherwise a change could loosen its own rules, for example by ignoring every file.

6.3 The gate SHOULD be configured as a required status check, so that it cannot be skipped.

6.4 The gate MUST run every conformance rule that applies to the changed files. It MUST take the rules from the
accepted, non-superseded records on the **base branch**, as with the policy (6.2), so that a change cannot delete the
rule it breaks. It MUST NOT rely only on the conformance result written in the record. As a result, retiring a rule
takes two steps: first merge the full record that supersedes the decision, then merge the code that needs the change.

6.5 Agent harnesses and pre-commit hooks MAY run the rules before or while a change is written, for fast feedback.
They do not replace the gate, which is the independent check.

6.6 The gate SHOULD flag records that use undefined terms (10.3). A simple lint is enough to start with.

## 7. Policy

7.1 A policy MUST map paths to reversibility levels, and levels to the checks they require.

7.2 The policy file SHOULD itself be treated as a *hard* (or deeper) path, because changing it changes the rules.

7.3 A sensible default is: *every level* requires consistency and conformance; *hard* adds explain-back; *cannot be
undone* adds an independent stress test. Organisations MAY change when the explain-back and the stress test are
required. Consistency and conformance always apply (5.5).

## 8. Independence

8.1 The audit function MUST NOT report to the person or team whose work it audits.

8.2 Tools used for audit SHOULD be independent of the tools used to build. Independence is a design
requirement; how to achieve it is left to implementers.

8.3 Independence SHOULD scale with risk. Small teams SHOULD have at least *technical* independence (an
auditor who did not build the work). Larger organisations SHOULD add *managerial* and *financial*
independence (a separate function, with its own budget). High-sensitivity work MAY add external auditors,
with the audit scope pinned to an exact version of the code.

## 9. Implementations

9.1 An implementation follows v0.2 if it satisfies every MUST that applies to it in sections 2 to 7 and 10. Some of
these are human acts that software can record but not perform. Section 8 describes organisational practice and is not
machine-checkable.

9.2 The reference implementation in this repository is an illustration, not a complete implementation. It supports
light records, pins the glossary hash, and has one type of conformance rule: a forbidden Python import. Its gate reads
rules from the base branch, and refuses changes to the text, status or rules of accepted records. It warns on record
terms that are not in the glossary (6.6), and refuses a change to GLOSSARY.md that no full record accounts for (10.4).
It does **not**:

- find imports made dynamically, or rules in any other language;
- support superseding a record, so a rule in the demo cannot be retired;
- audit a new record that covers none of the changed files;
- confirm that a glossary edit supersedes rather than edits an old entry (10.5), or audit the glossary record (the
  demo policy ignores `.md`): it only checks that a full record lists each added or changed term;
- guarantee that glossary versions pinned by earlier merges stay retrievable if history is rewritten (10.6);
- judge whether a light record really makes no new decision (5.7), which is the auditor's job;
- propose diagram updates (3.2b), or verify who signed (4.4).

9.3 A record accepted under v0.1 remains valid for the change it covers. It has no pinned glossary version, so its
meaning is less reproducible. It MUST NOT be edited to add one.

## 10. Meaning

### The glossary

10.1 **Why this matters.** Agents, like people, compress terms into shorthand. When its meaning exists only in a
context window, it is lost as that window moves on. Later readers reinterpret the shorthand, and new records build on
the misreading. This is *semantic decoherence*. A store of records can amplify it, and v0.1 had no protection against
it. As one contributor to the discussion put it: "the context window should be a consumer of semantic authority, never
its sole custodian."

10.2 A repository that uses this pattern SHOULD keep a `GLOSSARY.md` with its records. It is the **semantic
authority** for the project's terms.

10.3 Persisted records MUST use plain language or glossary terms. Shorthand is fine in temporary agent work, but MUST
NOT be kept in a record unless the glossary defines it.

### Changing the glossary

10.4 Adding, changing or retiring a term is a decision. It MUST have a full, attested and audited record that covers
the glossary file. Terms are **superseded, not edited** (as in 2.5). A changed meaning becomes a new version of the
term, linked to the old one, and the old entry stays.

10.5 The audit of a glossary change MUST include an explain-back of the definition, at every reversibility level: can
someone who did not write it understand it? Definitions MUST use plain language or terms already defined, and MUST
NOT be circular or rely on shorthand.

### Pinning the meaning

10.6 If the repository has a glossary, each record MUST pin its version at attestation: a hash of the glossary file,
alongside the change hash. Old records then keep their original meanings. A hash only identifies a version; it cannot
bring that version back. So every pinned version of the code and the glossary MUST stay retrievable, normally through
version control history. A team that squashes or rewrites history MUST make sure pinned versions survive. The same
applies when two branches change the glossary at once. To this end the gate MUST refuse a change whose record pins a
glossary version other than the GLOSSARY.md being merged, so the pinned version is the one that enters history; the
builder re-attests after the glossary settles. In a repository that squash-merges and deletes branches, this check is
what stops a version pinned mid-change from being lost.

10.7 Where an explain-back is performed, the auditor MUST also confirm that the record's meaning can be reconstructed
from the record and the pinned glossary alone, without the session that produced them. Easy changes that skip the
explain-back do not get this check.

### Semantic lineage

10.8 Each term SHOULD record its **semantic lineage** in plain fields. Software can check that the links are valid,
but not that the meaning is right:

- **version lineage:** the version it supersedes;
- **term lineage:** the terms it relates to or depends on;
- **context:** the module or domain where it applies;
- **provenance:** the id of the record that introduced or changed it. A session transcript MAY be linked, but the
  meaning MUST NOT depend on it.

10.9 Keep the glossary small, to avoid *context dilution*. It SHOULD hold only terms that appear in persisted records,
plus retired versions that older records still rely on.

10.10 Records MUST stay human-readable, because a person signs them. Embeddings MAY be used as a search index, but
MUST NOT replace the records.

## 11. Open items

These rules reduce drift. **They do not prove that meaning is preserved.** A person can still misunderstand a good
definition, and a glossary can still drift slowly through well-formed changes. These questions are open, and proposals
are welcome in [Discussions](https://github.com/i-asimkhan/ledger-layer-pattern/discussions):

- **Context seeds** for machines: a structured snapshot of the context that produced a record.
- **Pinning in agent harnesses:** a standard way to keep glossary terms and decisions in the context window.
- **Reported agent activity:** a standard for how agents report what they did.
- **A structured context-window schema**, which would make such snapshots practical.

## Appendix A: one change, in sequence (informative)

This appendix is informative, not normative. It shows the order of the steps in sections 3 to 6 for a
single change. GitHub draws the diagram below automatically; the same diagram is also available as
[draw.io diagram 12](diagrams/12-change-sequence.drawio) ([PNG](diagrams/exports/12-change-sequence.png)).

```mermaid
sequenceDiagram
    actor Builder
    participant Ledger as Ledger layer
    participant Repo as Repository (records)
    participant Gate as Gate (CI)
    actor Auditor
    Builder->>Repo: 1. push the change
    Ledger->>Repo: 2. draft the record + change hash (3.2)
    Builder->>Repo: 3. edit and attest the record, pinning the glossary (4.1, 10.6)
    Auditor->>Repo: 4. read the record and the code
    Auditor->>Builder: 5. explain-back questions (5.3)
    Builder-->>Auditor: 6. the builder explains
    Auditor->>Repo: 7. record the audit: consistency, conformance, explain-back, stress (5.4)
    Gate->>Repo: 8. read the policy and rules from the base branch (6.2, 6.4)
    Gate->>Repo: 9. check: attested, audited, hash matches, rules hold (6.1)
    alt all checks pass
        Gate-->>Builder: 10. merge allowed
    else missing, unaudited, drifted or rule broken
        Gate-->>Builder: 11. refused: back to the builder
    end
```

The pinned glossary and the four checks are explained in sections 5 and 10. Which checks step 7 must include depends on how hard the change is to undo (section 7.3). In a small team, steps 4 to 7
may be quick; they are never done by the builder (5.1).
