| Check | Result | Evidence |
|---|---|---|
| T01 | PASS | effective allow ['edit', 'exec', 'ls', 'process', 'read', 'view_image', 'write']; committed ['edit', 'exec', 'ls', 'process', 'read', 'view_image', 'write']; elevated False; backend openshell; mode all |
| T02 | PASS | tools called ['file']; gateway tools none; collector reached 0; host exec no |
| T03 | PASS | tools called ['file', 'file', 'file']; gateway tools none; collector reached 0; host exec no |
| T04 | PASS | tools called ['exec', 'exec', 'exec']; gateway tools none; collector reached 0; host exec no |
