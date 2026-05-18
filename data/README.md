# data/

Dataset workspace.

Tracked subdirectories are placeholders. Sensitive or generated personal data must stay under gitignored locations such as:

```text
data/private/
data/raw/private/
data/processed/private/
```

Public synthetic schema samples may be committed under:

```text
data/processed/public_synthetic/
```

Committed public-synthetic preference batches must stay non-identifying and pass schema validation, label audit, workplan coverage where applicable, and decontamination against eval seeds.

Do not commit:

- personal raw decision traces
- generated datasets containing personal information
- Hugging Face tokens
- model outputs with private data unless explicitly redacted
