from pathlib import Path

import pytest

from ledger import audit as audit_mod
from ledger import check as check_mod
from ledger import draft as draft_mod
from ledger.policy import Policy, glob_to_regex
from ledger.records import Record, change_hash, find, glossary_hash

from conftest import commit_change, git

VIEW = "app/view/order_view.py"            # level: easy
MODEL = "app/model/order.py"               # level: hard
MIGRATION = "db/migrations/003_add_notes.sql"  # level: cannot_undo


def result(root):
    return {f.path: f for f in check_mod.check(root, "main")}


def full_flow(root, files, title="A change", auditor="Sam Auditor", explain="Builder explained it.",
              stress="", edit=True):
    """draft -> (edit) -> attest -> audit, returning the record."""
    policy = Policy.load(root)
    rec = draft_mod.draft(root, policy, files, title)
    if edit:
        rec.body = rec.body.replace("TODO: state what was decided, in plain words.", "We decided X, because Y.")
        rec.save()
    audit_mod.attest(root, rec, "Avery Builder")
    return audit_mod.audit(root, policy, Record.load(rec.path), auditor, explain, stress)


# ---- policy -------------------------------------------------------------
def test_glob_and_levels():
    assert glob_to_regex("db/migrations/**").match("db/migrations/001.sql")
    assert glob_to_regex("**/*.md").match("docs/a/b.md") and glob_to_regex("**/*.md").match("a.md")
    assert not glob_to_regex("app/*.py").match("app/model/order.py")
    policy = Policy.load(Path(__file__).resolve().parent.parent / "demo-app")
    assert policy.level_for("db/migrations/001.sql") == "cannot_undo"
    assert policy.level_for(MODEL) == "hard"
    assert policy.level_for(VIEW) == "easy"
    assert policy.level_for_paths([VIEW, MODEL]) == "hard"  # the deepest level wins


def test_change_hash_ignores_line_endings(tmp_path):
    (tmp_path / "a.txt").write_bytes(b"one\ntwo\n")
    h1 = change_hash(tmp_path, ["a.txt"])
    (tmp_path / "a.txt").write_bytes(b"one\r\ntwo\r\n")
    assert change_hash(tmp_path, ["a.txt"]) == h1
    (tmp_path / "a.txt").write_bytes(b"one\ntwo!\n")
    assert change_hash(tmp_path, ["a.txt"]) != h1


# ---- the gate -----------------------------------------------------------
def test_gate_fails_without_a_record(repo):
    commit_change(repo, VIEW, "# changed\n")
    f = result(repo)[VIEW]
    assert not f.ok and "no Ledger record" in f.problems[0]


def test_ignored_files_need_no_record(repo):
    commit_change(repo, "NOTES.md", "notes\n")
    assert check_mod.check(repo, "main") == []


def test_unattested_and_unaudited_records_fail(repo):
    commit_change(repo, VIEW, "# changed\n")
    draft_mod.draft(repo, Policy.load(repo), [VIEW], "A change")
    problems = result(repo)[VIEW].problems
    assert any("not attested" in p for p in problems) and any("not audited" in p for p in problems)


def test_full_flow_passes(repo):
    commit_change(repo, VIEW, "# changed\n")
    full_flow(repo, [VIEW])
    f = result(repo)[VIEW]
    assert f.ok and f.warnings == []


def test_gate_detects_drift_after_audit(repo):
    commit_change(repo, VIEW, "# changed\n")
    full_flow(repo, [VIEW])
    commit_change(repo, VIEW, "# changed again, after the audit\n")
    assert any("drifted" in p for p in result(repo)[VIEW].problems)


def test_nobody_audits_their_own_work(repo):
    commit_change(repo, VIEW, "# changed\n")
    policy = Policy.load(repo)
    rec = draft_mod.draft(repo, policy, [VIEW], "A change")
    audit_mod.attest(repo, rec, "Avery Builder")
    with pytest.raises(SystemExit, match="nobody audits their own work"):
        audit_mod.audit(repo, policy, Record.load(rec.path), "avery builder")
    # even a forged record is caught by the gate
    rec = Record.load(rec.path)
    rec.meta["audit"] = {"auditor": "Avery Builder", "date": "x", "status": "pass",
                         "checks": {"consistency": {"done": True, "result": "pass"}}}
    rec.save()
    assert any("nobody audits their own work" in p for p in result(repo)[VIEW].problems)


def test_depth_follows_reversibility(repo):
    commit_change(repo, MODEL, "# model changed\n")
    commit_change(repo, MIGRATION, "ALTER TABLE orders ADD notes TEXT;\n")
    policy = Policy.load(repo)
    # 'hard' needs explain-back
    rec = draft_mod.draft(repo, policy, [MODEL], "Model change")
    audit_mod.attest(repo, rec, "Avery Builder")
    with pytest.raises(SystemExit, match="explain_back"):
        audit_mod.audit(repo, policy, Record.load(rec.path), "Sam Auditor")
    # 'cannot_undo' needs explain-back and a stress test
    rec2 = draft_mod.draft(repo, policy, [MIGRATION], "Add notes column")
    audit_mod.attest(repo, rec2, "Avery Builder")
    with pytest.raises(SystemExit, match="stress"):
        audit_mod.audit(repo, policy, Record.load(rec2.path), "Sam Auditor", explain_back="explained")
    audit_mod.audit(repo, policy, Record.load(rec2.path), "Sam Auditor", "explained", "ran 200 adversarial inputs")
    assert result(repo)[MIGRATION].ok
    assert not result(repo)[MODEL].ok  # still unaudited


def test_gate_enforces_current_policy_not_the_record(repo):
    """A record audited at a shallow depth cannot launder a deep change."""
    commit_change(repo, MIGRATION, "ALTER TABLE orders ADD notes TEXT;\n")
    policy = Policy.load(repo)
    rec = draft_mod.draft(repo, policy, [MIGRATION], "Add notes column")
    audit_mod.attest(repo, rec, "Avery Builder")
    rec = Record.load(rec.path)
    rec.meta["audit"] = {"auditor": "Sam Auditor", "date": "x", "status": "pass",
                         "checks": {"consistency": {"done": True, "result": "pass"}}}
    rec.save()
    problems = result(repo)[MIGRATION].problems
    assert any("explain_back" in p for p in problems) and any("stress" in p for p in problems)


def test_zero_edit_is_flagged(repo):
    commit_change(repo, VIEW, "# changed\n")
    full_flow(repo, [VIEW], edit=False)
    f = result(repo)[VIEW]
    assert f.ok and any("zero edits" in w for w in f.warnings)
    # it can be made a hard failure, but the rule must change on the base branch (main), not in the pull request
    git(repo, "checkout", "main")
    policy_file = repo / "ledger.yml"
    policy_file.write_text(policy_file.read_text().replace("zero_edit: warn", "zero_edit: fail"), encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-m", "make zero-edit signatures fail")
    git(repo, "checkout", "feature")
    git(repo, "merge", "main", "--no-edit")
    assert not result(repo)[VIEW].ok and any("zero edits" in p for p in result(repo)[VIEW].problems)


def test_a_pull_request_cannot_loosen_its_own_gate(repo):
    """The policy is read from the base branch. Editing ledger.yml in the branch must not switch the gate off."""
    policy_file = repo / "ledger.yml"
    policy_file.write_text(policy_file.read_text().replace("ignore:\n", 'ignore:\n  - "**"\n'), encoding="utf-8")
    commit_change(repo, VIEW, "# changed in the same pull request\n")
    findings = result(repo)
    assert not findings[VIEW].ok and "no Ledger record" in findings[VIEW].problems[0]
    assert not findings["ledger.yml"].ok  # changing the policy needs an audited record too
    _, source = Policy.load_from_base(repo, "main")
    assert source.startswith("read from main")


def test_first_adoption_falls_back_with_a_warning(tmp_path):
    import shutil
    from conftest import DEMO, SKIP, git

    root = tmp_path / "shop"
    shutil.copytree(DEMO, root, ignore=shutil.ignore_patterns(*SKIP))
    (root / "ledger.yml").rename(tmp_path / "ledger.yml.hold")  # main has no policy yet
    for args in (("init", "-b", "main"), ("config", "user.name", "T"), ("config", "user.email", "t@example.invalid"),
                 ("config", "commit.gpgsign", "false"), ("add", "-A"), ("commit", "-m", "initial"),
                 ("checkout", "-b", "feature")):
        git(root, *args)
    (tmp_path / "ledger.yml.hold").rename(root / "ledger.yml")
    commit_change(root, VIEW, "# changed\n")
    _, source = Policy.load_from_base(root, "main")
    assert source.startswith("WARNING")
    assert not check_mod.check(root, "main")[0].ok  # the branch's policy still applies, so the gate still works


# ---- drafting ------------------------------------------------------------
def test_attest_computes_edited_flag(repo):
    commit_change(repo, VIEW, "# changed\n")
    policy = Policy.load(repo)
    rec = draft_mod.draft(repo, policy, [VIEW], "A change")
    assert audit_mod.attest(repo, find(repo / policy.records_dir, rec.id), "Avery").meta["edited_by_builder"] is False


# ---- v0.2: conformance, light records, pinned glossary ------------------
RULE_RECORD = "0100-keep-the-model-independent-of-the-view.md"


def accept_demo_rule(root):
    """Put the rule record that ships with the demo app on main, then return to the feature branch."""
    shipped = Path(__file__).resolve().parent.parent / "demo-app" / "records" / RULE_RECORD
    git(root, "checkout", "main")
    commit_change(root, f"records/{RULE_RECORD}", shipped.read_text(encoding="utf-8"))
    git(root, "checkout", "feature")
    git(root, "merge", "main")


def test_conformance_rule_passes(repo):
    accept_demo_rule(repo)
    commit_change(repo, MODEL, "import math\n")
    rec = full_flow(repo, [MODEL])
    assert rec.meta["audit"]["checks"]["conformance"]["result"] == "pass"
    assert result(repo)[MODEL].ok


@pytest.mark.parametrize("line", ["import app.view.order_view", "from app.view import order_view",
                                  "from app import view", "from ..view import order_view", "from .. import view"])
def test_conformance_rule_refuses_a_forbidden_import(repo, line):
    """The record is honest and its hash matches, but the code breaks an accepted decision."""
    accept_demo_rule(repo)
    commit_change(repo, MODEL, line + "\n")
    with pytest.raises(SystemExit, match="model-not-view"):
        full_flow(repo, [MODEL])
    problems = result(repo)[MODEL].problems
    assert any("model-not-view" in p for p in problems) and not any("drifted" in p for p in problems)


def test_gate_uses_the_base_rules_even_if_the_branch_deletes_them(repo):
    accept_demo_rule(repo)
    (repo / "records" / RULE_RECORD).unlink()
    commit_change(repo, MODEL, "from app.view import order_view\n")
    full_flow(repo, [MODEL])  # this audit passes, because the rule is gone from the branch
    findings = result(repo)
    assert any("model-not-view" in p for p in findings[MODEL].problems)
    assert not findings[f"records/{RULE_RECORD}"].ok


def test_an_accepted_rule_cannot_be_removed_on_its_own(repo):
    """Otherwise one change could remove the rule, and a later one could break it."""
    accept_demo_rule(repo)
    rec = Record.load(repo / "records" / RULE_RECORD)
    rec.meta["conformance_rules"] = []
    rec.save()
    git(repo, "commit", "-am", "remove the rule, change nothing else")
    assert not result(repo)[f"records/{RULE_RECORD}"].ok


def test_a_rule_that_cannot_be_checked_fails_closed(repo):
    accept_demo_rule(repo)
    commit_change(repo, MODEL, "def broken(:\n")
    assert any("cannot check" in p for p in result(repo)[MODEL].problems)


def test_light_record(repo):
    accept_demo_rule(repo)
    commit_change(repo, VIEW, "# typo fixed\n")
    policy = Policy.load(repo)
    rec = draft_mod.draft(repo, policy, [VIEW], "Fix a typo", kind="light", complies_with=["0100"])
    assert "## Decision" not in rec.body
    rec.body = "# Fix a typo\n\nComment only. No new decision.\n"
    audit_mod.attest(repo, rec, "Avery Builder")
    audit_mod.audit(repo, policy, rec, "Sam Auditor")
    assert result(repo)[VIEW].ok
    rec.meta["complies_with"] = ["9999"]
    rec.meta["terms_introduced"] = ["new term"]
    rec.save()
    problems = result(repo)[VIEW].problems
    assert any("9999" in p for p in problems) and any("cannot introduce" in p for p in problems)


def _audited_record_for_model(repo, body):
    """A hard-level record covering MODEL, with a custom body, attested and audited (for the lint tests)."""
    commit_change(repo, MODEL, "import math\n")
    policy = Policy.load(repo)
    rec = draft_mod.draft(repo, policy, [MODEL], "A model change")
    rec.body = body
    rec.save()
    audit_mod.attest(repo, rec, "Avery Builder")
    audit_mod.audit(repo, policy, Record.load(rec.path), "Sam Auditor", "Builder explained it.")
    return result(repo)[MODEL]


def test_undefined_terms_warn_not_fail(repo):
    f = _audited_record_for_model(repo, "# A model change\n\n## Decision\n\nRoute prices through the `widget "
                                        "catalogue` and the ACL.\n")
    assert f.ok  # SPEC 6.6 is a warning, not a gate failure
    assert any("widget catalogue" in w and "ACL" in w for w in f.warnings)


def test_defined_terms_do_not_warn(repo):
    f = _audited_record_for_model(repo, "# A model change\n\n## Decision\n\nPrices stay in the `model layer`, "
                                        "never the `view layer`.\n")
    assert f.ok and not any("not defined" in w for w in f.warnings)


def test_glossary_change_needs_a_full_record_listing_the_term(repo):
    g = repo / "GLOSSARY.md"
    commit_change(repo, "GLOSSARY.md",
                  g.read_text(encoding="utf-8") + "\n## order total\n\n- **definition:** the sum due.\n")
    f = result(repo)["GLOSSARY.md"]
    assert not f.ok and any("order total" in p for p in f.problems)


def test_glossary_change_with_a_full_record_passes(repo):
    g = repo / "GLOSSARY.md"
    policy = Policy.load(repo)
    g.write_text(g.read_text(encoding="utf-8") + "\n## order total\n\n- **definition:** the sum due.\n",
                 encoding="utf-8")
    rec = draft_mod.draft(repo, policy, ["GLOSSARY.md"], "Define order total")
    rec.meta["terms_introduced"] = ["order total"]
    rec.save()
    git(repo, "add", "-A")
    git(repo, "commit", "-m", "add a term with a full record")
    assert result(repo)["GLOSSARY.md"].ok


def test_gate_refuses_a_glossary_pin_lost_to_squash_merge(repo):
    """Squash-merge can drop a glossary version pinned mid-PR, so the pin must equal the merged GLOSSARY.md."""
    commit_change(repo, VIEW, "# changed\n")
    full_flow(repo, [VIEW])
    assert result(repo)[VIEW].ok
    commit_change(repo, "GLOSSARY.md",
                  (repo / "GLOSSARY.md").read_text(encoding="utf-8") + "\nterm: a late edit, never re-attested.\n")
    assert any("glossary" in p.lower() for p in result(repo)[VIEW].problems)


def test_attest_pins_the_glossary(repo):
    commit_change(repo, VIEW, "# changed\n")
    rec = full_flow(repo, [VIEW])
    pinned = rec.meta["glossary_hash"]
    assert pinned and pinned == glossary_hash(repo)
    glossary = repo / "GLOSSARY.md"
    glossary.write_text(glossary.read_text(encoding="utf-8") + "\nA later change.\n", encoding="utf-8")
    assert Record.load(rec.path).meta["glossary_hash"] == pinned != glossary_hash(repo)
    glossary.unlink()
    assert glossary_hash(repo) is None
