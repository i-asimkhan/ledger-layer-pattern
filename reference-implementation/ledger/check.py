"""Step 3, the gate: a change passes only with a signed, audited record that still matches the code."""
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from .audit import same_person
from .conformance import violations
from .policy import Policy
from .records import Record, change_hash, glossary_hash, load_all


@dataclass
class Finding:
    path: str
    record: str = ""
    problems: list = field(default_factory=list)
    warnings: list = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.problems


def changed_files(root: Path, base: str) -> list:
    """Files changed on this branch relative to `base`, as paths relative to `root`."""
    out = subprocess.run(["git", "-C", str(root), "diff", "--name-only", "--relative", "--no-renames",
                          f"{base}...HEAD"], capture_output=True, text=True)
    if out.returncode != 0:
        raise SystemExit(f"git diff against '{base}' failed: {out.stderr.strip()}\n"
                         "hint: the base branch and its history must be available. In GitHub Actions, "
                         "use the ledger action (it fetches them), or checkout with fetch-depth: 0.")
    return [p for p in out.stdout.splitlines() if p]


def records_at(root: Path, ref: str, records_dir: str) -> list:
    """The records as they are at a git ref, so a change cannot edit the decisions it is checked against."""
    def git(*args):
        out = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8")
        if out.returncode != 0:
            raise SystemExit(f"cannot read the records at '{ref}': {out.stderr.strip()}")
        return out.stdout
    paths = [p for p in git("ls-tree", "--name-only", ref, f"{records_dir}/").splitlines() if p.endswith(".md")]
    return [Record.parse(p, git("show", f"{ref}:./{p}")) for p in paths]


def altered_records(root: Path, base: str, records_dir: str) -> list:
    """Accepted records are frozen (SPEC 2.5). Otherwise one change could remove a rule and the next break it."""
    fork = subprocess.run(["git", "-C", str(root), "merge-base", base, "HEAD"], capture_output=True, text=True)
    if fork.returncode != 0:
        raise SystemExit(f"cannot find where this branch left '{base}': {fork.stderr.strip()}")
    findings = []
    for old in records_at(root, fork.stdout.strip(), records_dir):
        if old.meta.get("status") != "accepted":
            continue
        path = Path(root) / old.path
        new = Record.load(path) if path.is_file() else None
        if new is None or new.body != old.body or any(
                new.meta.get(k) != old.meta.get(k) for k in ("id", "status", "conformance_rules")):
            findings.append(Finding(old.path.as_posix(), old.id, ["an accepted record was changed or removed"]))
    return findings


def verify_record(root: Path, policy: Policy, rec: Record, accepted=()):
    """Return (problems, warnings) for one record. `accepted` holds the ids accepted on the base branch."""
    m, problems, warnings = rec.meta, [], []
    kind = m.get("kind", "full")  # v0.1 records have no kind: they are full records
    if kind not in ("full", "light"):
        problems.append(f"unknown record kind '{kind}' (use full or light)")
    if kind == "light" and (m.get("terms_introduced") or m.get("conformance_rules")):
        problems.append("a light record makes no new decision, so it cannot introduce terms or rules")
    for rid in m.get("complies_with") or []:
        if str(rid) not in accepted:
            problems.append(f"complies_with names record {rid}, which is not accepted on the base branch")
    if not (m.get("attested_by") and m.get("attested_at")):
        problems.append("not attested by the builder")
    audit = m.get("audit") or {}
    if audit.get("status") != "pass":
        problems.append(f"not audited (audit status: {audit.get('status', 'pending')})")
    else:
        if same_person(audit.get("auditor"), m.get("attested_by")):
            problems.append("the auditor is the builder: nobody audits their own work")
        level = policy.level_for_paths(m.get("covers", []))  # current policy, not what the record claims
        checks = audit.get("checks") or {}
        for name in policy.required_checks(level):
            c = checks.get(name) or {}
            done = c.get("result") == "pass" if name == "consistency" else bool(c.get("done")) and bool(str(c.get("note", "")).strip())
            if not done:
                problems.append(f"'{level}' changes require the '{name}' check, and it is missing")
    if m.get("change_hash") != change_hash(root, m.get("covers", [])):
        problems.append("the record and the code have drifted: the change hash no longer matches")
    pinned = m.get("glossary_hash")
    if pinned is not None and pinned != glossary_hash(root):
        problems.append("the record pins a glossary version other than the GLOSSARY.md being merged: re-attest "
                        "after the glossary settles (squash-merge repos rely on this, SPEC 10.6)")
    if m.get("drafted_by") != "human" and m.get("edited_by_builder") is False:
        (problems if policy.zero_edit == "fail" else warnings).append("the builder signed the drafted record with zero edits")
    return problems, warnings


def check(root: Path, base: str) -> list:
    """Check every changed file that needs a record. Returns a list of Findings.
    The policy comes from the base branch (see Policy.load_from_base), never from the change under test."""
    root = Path(root)
    policy, _ = Policy.load_from_base(root, base)
    records = sorted(load_all(root / policy.records_dir), key=lambda r: r.id, reverse=True)  # newest first
    base_records = records_at(root, base, policy.records_dir)
    accepted = {r.id for r in base_records if r.meta.get("status") == "accepted"}
    changed = changed_files(root, base)
    broken = violations(root, base_records, changed)  # recomputed here: the audit's own result is not trusted
    cache, findings = {}, altered_records(root, base, policy.records_dir)
    for path in changed:
        if policy.ignored(path):
            if path in broken:
                findings.append(Finding(path, problems=list(broken[path])))
            continue
        rec = next((r for r in records if path in (r.meta.get("covers") or [])), None)
        if rec is None:
            findings.append(Finding(path, problems=["no Ledger record covers this file"] + broken.get(path, [])))
            continue
        if rec.id not in cache:
            cache[rec.id] = verify_record(root, policy, rec, accepted)
        problems, warnings = cache[rec.id]
        findings.append(Finding(path, rec.id, problems + broken.get(path, []), list(warnings)))
    return findings
