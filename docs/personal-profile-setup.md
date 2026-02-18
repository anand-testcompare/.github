# Personal Profile Setup

For personal accounts, GitHub profile content is driven by a repository named exactly:

- `<username>/<username>`

For this account:

- `anand-testcompare/anand-testcompare`

## Steps

1. Keep `anand-testcompare/.github` for default templates and shared docs.
2. Keep profile content in `anand-testcompare/anand-testcompare/README.md`.
3. If you want grouped repository sections, generate that README from live repo metadata.

## Generate Grouped Profile README

From this `.github` repo:

```bash
python3 scripts/generate_profile_readme.py \
  --owner anand-testcompare \
  --output ../anand-testcompare/README.md \
  --include-private
```

## Important

Listing private repositories in profile README makes those names public.
