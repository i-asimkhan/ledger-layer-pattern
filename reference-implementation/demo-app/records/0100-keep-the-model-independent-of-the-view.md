---
id: '0100'
kind: full
title: Keep the model independent of the view
status: accepted
covers:
- GLOSSARY.md
complies_with: []
spec: BAKE-1
reversibility: easy
change_hash: sha256:01e09171163255b01586fe838eff4c0b2d8ad073462668bae8291de607a3c86b
glossary_hash: sha256:98e4f12dd65dc52b3808d5380752c56a1c204c108f7ce5bad31ebe7e09791f2f
terms_introduced:
- model layer
- view layer
conformance_rules:
- id: model-not-view
  type: forbidden_import
  paths: app/model/**
  module: app.view
drafted_by: template
draft_body_hash: sha256:f72469edf9a6141822bd85e63ebcd20bc6c2c6bd76ffdf29492e934739f60cd9
attested_by: Avery Baker
attested_at: '2026-11-21T12:00:00+00:00'
edited_by_builder: true
audit:
  auditor: Sam Reyes
  date: '2026-11-21T12:00:00+00:00'
  status: pass
  checks:
    consistency:
      done: true
      result: pass
    conformance:
      done: true
      result: pass
    explain_back:
      done: true
      note: Builder explained both terms and the rule using only this record and the
        glossary.
---
# Keep the model independent of the view

## Context

Prices must be testable without showing anything to a customer.

## Decision

The model layer must not import the view layer.

## Alternatives considered

- Rely on reviewers to notice: nothing to set up, but easy to miss.

## Consequences

The view layer may use the model layer, never the other way round. The gate checks this on every change.
