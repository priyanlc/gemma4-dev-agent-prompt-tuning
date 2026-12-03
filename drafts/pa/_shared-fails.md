## When a call fails
- A call repeated unchanged fails again. Change the call or change the method; never resend it.
- `FileEditError` (span not found): re-read the lines and use a shorter `old_string`, ideally one distinctive line with no quotes, backslashes or trailing colon.
- "`old_string` is missing" or "mandatory input parameters are not present": the call itself was malformed. Resend it with `filepath`, `old_string` and `new_string` in that order and a one-line `old_string`.
- Second failure on the same spot: stop calling `edit_file` there. Apply the change with `run_command` instead: `sed -i 's/old text/new text/' path/file.py` for a one-line change, or a short `python3 - <<'EOF'` script that reads the file, replaces the exact text once and writes it back. Then `read_file` the lines to confirm.
