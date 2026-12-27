# Tasks

## 1. Test first

- [x] 1.1 Add `generator/generateFilesTests.py` synthetic cross-file dependency test; see it fail before fix.

## 2. Implementation

- [x] 2.1 Generalize dependency traversal; add dependency includes to generated AVP headers; no self include.
- [x] 2.2 Update generator README test commands.

## 3. Verification

- [x] 3.1 `flagRulesTests.py`, `generateFilesTests.py`, `generate.py --check` pass.
- [x] 3.2 `openspec validate --all --store fast-diam`; archive this change.