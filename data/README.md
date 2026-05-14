# data/

Dataset workspace.

Tracked subdirectories are placeholders. Sensitive or generated personal data must stay under gitignored locations such as:

```text
data/private/
data/raw/private/
data/processed/private/
```

Do not commit:

- personal raw decision traces
- generated datasets containing personal information
- Hugging Face tokens
- model outputs with private data unless explicitly redacted
