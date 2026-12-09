# Critic round template

```markdown
# Critic <date> (round <n>, <HH:MM>)

## Open findings, ranked
| # | Claim (where) | Verdict | Evidence | Cheapest settling test (cost, machine) | Owner |
|---|---|---|---|---|---|
| 1 | <claim> (`file:line`) | wrong | <number, label> | <command / experiment> | <worker> |

## Round <n> notes
### <claim>
- Checklist answers that decided it (measured/modelled, floor, n, gate, baseline, worst case, rule, arms, timing,
  projection).
- What would change the verdict.

## Closed
| Finding | Settling test | Result | New verdict |
```

Rank by (risk to the decision) x (likelihood the claim is wrong). Wrong before weak before holds; a "holds" stays in the
round with what made it hold.
