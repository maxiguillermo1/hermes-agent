# Hermes Agent global policies

Canonical copies of Maxi Guillermo's Hermes governance policies. These files are
seeded into `$HERMES_HOME` by `scripts/bootstrap-hermes-policies.sh` and
`tools/policies_sync.py` on install and update.

| File | Role |
|------|------|
| `ENGINEERING-CONSTITUTION.md` | Highest-priority engineering standard |
| `SEMHREH-ADVERSARIAL-REVIEW.md` | Mandatory adversarial verification layer under the constitution |

## Priority order

1. Safety and system restrictions
2. Repository-specific rules
3. Engineering Constitution
4. semreH Adversarial Review
5. Project architecture
6. User task instructions

## Skills

- `engineering-constitution` — operational checklist for the constitution
- `adversarial-verification` — operational checklist for semreH

## Verify installation

```bash
./scripts/verify-hermes-policies.sh
```

## Re-seed after customization

If you edited a policy file and want to restore the bundled copy:

```bash
./scripts/bootstrap-hermes-policies.sh --force-policies
```
