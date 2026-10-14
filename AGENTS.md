# MediScript AI Engineering Rules

1. Inspect existing code before proposing changes.
2. Never fabricate OCR predictions, training losses,
   benchmark metrics, or execution timings.
3. Never claim a model was trained unless real
   weights were updated and saved.
4. Never silently replace failed model inference
   with mock predictions.
5. Preserve the existing backend API contract unless
   a change is explicitly approved.
6. Never represent unverified medicine data as
   clinically safe or human-verified.
7. Do not install dependencies or modify files
   before approval during audit tasks.
8. Implement only the approved scope.
9. Run relevant tests after every implementation.
10. Report actual commands, outputs, changed files,
    failures, and unresolved issues.
11. Separate verified facts from assumptions.
12. Stop when the approved task is complete.