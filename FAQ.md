# FAQ

## Isn't this just ADRs?

ADRs are the right starting point. An architecture decision record is a short document that captures one
decision, kept in the repository, never edited once accepted, and superseded instead (as Martin Fowler
describes it: [source](https://www.martinfowler.com/bliki/ArchitectureDecisionRecord.html)). This pattern
builds on that idea and adds four things an ADR does not give you by itself:

1. the record is **drafted automatically** for every change that needs one;
2. it is **bound to the code** by a change hash, so drift is detectable;
3. the builder **attests** to it, and the record shows whether they edited the draft;
4. a different person **audits** it, and a **gate** refuses changes without an audited record.

## Is this new?

The parts are not. The pattern builds on architecture decision records, independent verification and validation
(IV&V), the IIA Three Lines Model and, since v0.2, architecture fitness functions
([*Building Evolutionary Architectures*](https://evolutionaryarchitecture.com/)). Ken W Alger's [Reasoning Ledger](https://dev.to/kenwalger/designing-a-reasoning-ledger-record-22eo), which
records why AI agents decide what they do, is a close cousin. What is proposed here is the combination: a record for
every change that needs one, signed by a builder, checked by a gate and audited by someone else.

## Isn't this code review?

Code review looks at a diff. The audit here checks the *record against the work*, and it goes further than
reading: the auditor asks the builder to explain the change in their own words (comprehension), and runs
independent stress and adversarial tests (behaviour). The auditor is also a distinct role, independent of the
team that built the change. A reviewer who approves a diff has not necessarily understood it, which is the
problem this pattern is aimed at.

## Won't it slow us down?

It adds work, and I won't pretend otherwise. Three things keep it manageable: the Ledger drafts the record
for you, audit depth scales with how hard a change is to undo (under the default policy, an easy change needs
only the automatic consistency and conformance checks; hard and irreversible changes also need an explain-back, and
irreversible ones an independent stress test), and you can start with one risky area instead of the whole codebase. The
argument for the cost is that building has become cheaper, and part of that saving is worth reinvesting in
assurance. That is an argument, not a measurement. I do not have cost data.

## Doesn't this create more paperwork?

It would if every change needed a full record. Since v0.2, only a change that makes a **new decision** needs one. Other
changes can use a **light record**: the files, the hash, the signature and the accepted records they follow. The
auditor checks that a light record isn't hiding a new decision (SPEC 2.6 to 2.8 and 5.7).

## A hash only proves the record matches the code. What stops a change from breaking an earlier decision?

In v0.1, only the auditor's judgement did. That gap was raised in the r/softwarearchitecture discussion (Nov 2026).
Since v0.2, an accepted decision can carry **conformance rules**, such as "module `orders` must not import from
`billing`". The gate reads them from the base branch, so a change can't delete the rule it breaks (SPEC 5.6 and 6.4).
Not every decision can be written as a rule, and the rest still depend on people. The record explains the decision and
the rules check the code, so you need both.

## Why not check conformance before the code is written?

You can. An agent harness or a pre-commit hook can run the rules early, for fast feedback. But whoever makes the change
often controls those tools too. The gate in CI is the independent check, so it's the one that counts (SPEC 6.5).

## What about agents inventing their own shorthand?

Shorthand is fine while an agent is working, but not in a record that is kept. Records use plain language or terms from
`GLOSSARY.md`, and each record pins the glossary version it was written with. In the explain-back, the auditor checks
that the meaning is clear from the record and that glossary alone (SPEC section 10). Records aren't stored as
embeddings, because a person has to read what they sign. Embeddings can still be used as a search index.

## Can't the glossary drift just like the records?

Yes. That's why a term changes only through a full, audited record. A new meaning becomes a new version and never
replaces the old one. Each term also records its history and related terms (SPEC 10.4 to 10.9). This reduces drift, but
**it doesn't prove that meaning is preserved**. SPEC section 11 lists what is still open: context seeds, pinning terms in
agent harnesses, a standard for reported agent activity, and a structured context-window schema. Ideas are welcome in
[Discussions](https://github.com/i-asimkhan/ledger-layer-pattern/discussions).

## How is this different from Osmani's intent ledger?

Addy Osmani writes: "Treat AGENTS.md as your intent ledger, not your config."
([source](https://addyosmani.com/blog/intent-debt/)). That is a practice: a file, kept by the team, that
records the reasons behind decisions, for people and tools to read. This pattern is a **layer in the
architecture**: it produces the evidence for every change by default, ties it to the code with a hash, and
hands it to independent auditors, with a gate that enforces it. The two fit together: his practice writes the
reasoning down, and this pattern gives it a home in the architecture and an independent check. The idea of writing
intent down is his and Storey's.

## Is the "Ledger" a blockchain?

No. It means a record of decisions kept with the code. A blockchain is not required, and none is used.

## Do I need AI to use this?

No. The reference implementation drafts records with a plain offline template, and no AI is involved. The
specification allows any drafting method (SPEC 3.5). The pattern works whether a change was written by hand or with tools, as long as there is a named builder,
a record, and an independent audit.

## Who audits the auditors?

Honestly, this is partly open. In a small team, the next stage of work tends to expose mistakes in the
previous one (testing exposes development problems, pilots expose testing gaps), and some checks are sampled.
In larger or high-sensitivity settings, a separate audit function reporting outside delivery, and external
auditors, add independence. The IIA's Three Lines Model describes internal audit as an independent third
line with external assurance providers alongside ([source](https://www.theiia.org/globalassets/documents/resources/the-iias-three-lines-model-an-update-of-the-three-lines-of-defense-july-2020/three-lines-model-updated-english.pdf)).

## Does an audit prevent failures?

No. Audits reduce risk. They cover one version of the work at one point in time, which is why the record
is pinned to a change hash. A 2026 preprint of 218 exploit incidents in blockchain security found that 105
of them (48%) involved a protocol that had at least one prior public audit, and noted that conventional
audits do not review things like key management, the deployment environment or the build pipeline
([source](https://arxiv.org/abs/2606.15465)). Treat that as one preprint, whose author is affiliated with an
audit firm.
