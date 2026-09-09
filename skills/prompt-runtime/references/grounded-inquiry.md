# Grounded inquiry

A question packet that is not grounded in a finding is a quiz. Search
first. Ask only what search cannot decide.

## Contents

- [Order](#order)
- [What to look for](#what-to-look-for)
- [How to search](#how-to-search)
- [Packets](#packets)
- [Count](#count)

## Order

1. Conversation — prior turns, open files, just-pasted artifacts.
2. Repo — failing tests, recent commits, named errors, the files a
   fragment could mean.
3. Local docs — README, project instruction files, the path the user
   already named.
4. External — only when the job needs a current fact the repo cannot
   supply.

Stop the walk when new facts stop changing the work. A durable repo
fact travels as a path plus "read before acting."

## What to look for

Name the gap before searching, so the search has a stop:

- Target — which file, symbol, or surface.
- Approach — which existing pattern the repo already uses.
- Scope — how far the change reaches.
- Context — current state, recent failures, constraints already
  stated.

Document findings as tagged facts (`[stated]`, `[repo:path]`,
`[entailed]`). Those become Recovered context or question options,
not a research essay.

## How to search

A multi-file or architecture question is a job for a read-only
chassis (`repo-cartographer`, `research-analyst`). The parent keeps
the digest. A single named path is a direct Read.

Pass the chassis everything it cannot see: the fragment, the error
string, the files already ruled out. A forked worker has no
conversation.

A long-running process (dev server, watcher, tail) starts in the
background. The next command polls only the output that decides the
question.

## Packets

Every surviving question is one decision. Options come from findings,
not from base knowledge:

- Two to four concrete options, each a thing that exists (a file, a
  pattern, a trade-off the repo already took).
- A one-line stake for each option so the pick is informed.
- A recommended default when one option is the conventional or
  reversible choice.
- What happens on silence (the default fires).
- Work that does not depend on the answer starts in the same turn.

"Other approach" is not an option. If the finding set is empty, the
gap is unrecoverable — say so, and still start the independent work.

## Count

Basis: each packet is one decision; a pile of packets is a brief, and
the runtime writes briefs as specs with tagged defaults, not as
interrogations.

| Open decisions after search | Packets |
|---|---|
| One missing referent or fork | 1–2 |
| Scope and approach both open | 3–4 |
| A major feature with several real forks | at most 6 |

More than six means infer conventional defaults, log them, and keep
moving. Prefer delivering over interrogating. A questions-only turn
is last resort: the missing fact would make the answer wrong or
unsafe.
