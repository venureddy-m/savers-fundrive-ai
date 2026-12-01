---
name: fix-defect
description: Diagnose and fix a bug with a failing regression test first. Use when asked to fix a defect, error or unexpected behaviour.
---

# Fix a defect

1. **Reproduce.** Find the code path and the expected behaviour (contract, requirement or test). Use the correlation ID from the error response if one was given.
2. **Write a failing test** that captures the defect at the lowest layer where it shows up.
3. **Find the root cause.** Fix the cause, not the symptom. Do not widen catch blocks or suppress errors.
4. **Make the minimal change** that turns the test green. Do not refactor unrelated code in the same change.
5. **Verify.** Run the `verify` skill. All existing tests must still pass unchanged, unless a test itself was wrong; if so, explain why.
6. **Report** the root cause, the fix, the regression test, and any related risks you noticed but did not change.
