---
name: summarize
track: core
kind: local_formatter
requires_env: []
inputs: [items, max_items, style]
outputs: [summary, item_count]
side_effect: false
---
# summarize

Takes a list of items (articles, tweets, search results) and returns a concise markdown summary. Use when the user asks for a summary, overview, or digest of collected items. Do NOT use when the user wants raw data or individual items — use `format` instead.

Arguments:
- `items`: list of item dicts with `title`, `url`, `source`, `summary` fields.
- `max_items`: integer, max items to include in summary (default 5).
- `style`: one of `brief`, `bullet`, `numbered` (default `brief`).