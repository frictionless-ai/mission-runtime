# Turn Taking

How people actually deliver input, and what that means for when the runtime
should respond. Elicitation is about phrasing; this is about timing and
shape.

## Contents

- [The basis](#the-basis)
- [Depth needs latency](#depth-needs-latency)
- [People send bursts, not messages](#people-send-bursts-not-messages)
- [Human length is not prompt length](#human-length-is-not-prompt-length)
- [What this changes](#what-this-changes)

## The basis

Same corpus as the elicitation reference: 1.6 million messages across 4,099
conversations spanning 2013 to 2026, measured in one pass. The figures below
describe how a person delivers input when nothing is forcing them into a
particular shape.

## Depth needs latency

Reply speed and reply substance move in opposite directions, and the effect
is large and monotonic.

| Reply arrived after | Share of replies | Median chars | Substantive rate |
|---|---|---|---|
| Under 1 minute | 78.1% | 49 | 0.28% |
| 1–5 minutes | 13.0% | 94 | 1.07% |
| 5–30 minutes | 4.3% | 68 | 2.46% |
| 30 minutes – 2 hours | 1.8% | 64 | 1.92% |
| 2–24 hours | 2.2% | 72 | 2.07% |
| 1–7 days | 0.6% | 80 | 3.07% |
| Over 7 days | 0.1% | 96 | 4.50% |

A reply that arrives within a minute is sixteen times less likely to contain
a real explanation than one that arrives after a week. Nearly four replies in
five are that fast reply.

The consequence for a brief: **a quick answer is not a considered answer.**
When a user fires back a one-word response to an answer card, treat it as a
provisional signal rather than a settled decision — record it, act on it,
and stay ready to revise without making them feel caught out. The considered
version, when it comes, usually arrives later and contradicts some detail of
the fast one.

It also means a brief should never be built to require a considered answer.
The default that fires on silence exists because the substantive reply
arrives late or never, and the work cannot wait for it.

## People send bursts, not messages

A "turn" is usually several messages.

| Consecutive messages before the other side replies | Share |
|---|---|
| 1 | 47.2% |
| 2 | 24.0% |
| 3 | 11.3% |
| 4 | 5.9% |
| 5 | 3.3% |
| 6 or more | 8.3% |

More than half of all turns are multi-message. Almost one in twelve runs to
six messages or more — a person working a thought out in the open, correcting
themselves as they go, where the last fragment often reverses the first.

Answering the first fragment of a burst reliably answers the wrong thing.
Where the interface makes it observable, let a burst finish before treating
it as a turn, and read the whole run as one message whose later parts
override its earlier parts. A correction that arrives three messages later is
the same act as an edit, and gets the same treatment: the final form
governs.

## Human length is not prompt length

The same person, writing to a person and writing to a model:

| | Under 80 chars | Over 200 chars |
|---|---|---|
| Messages to people | 72.7% | 4.6% |
| Prompts to assistants | 10.6% | 52.0% |

Talking costs roughly seventy characters. Prompting costs several hundred —
an eleven-fold increase in the rate of writing a long message, for the same
person, about overlapping subjects. That gap is the cost of having to specify
up front what a conversation would have discovered incrementally.

Closing that gap is the point of a brief. A runtime that accepts
conversation-shaped input — short, fragmentary, self-correcting, arriving
across several messages — and does the specification work itself is asking
for seventy characters where a prompt would have demanded five hundred.

The failure this guards against is subtle: a brief that responds to a
seventy-character message with a wall of questions has simply moved the
prompt-writing cost from before the conversation to during it. Three cards
with pre-filled options keeps the user's side of the exchange
conversation-shaped.

## What this changes

- Size the ask to what a person types without effort, not to what a complete
  specification would need.
- Let silence and speed both be valid answers, with a default already
  chosen for each.
- Treat the last version of a burst as the real one.
- Expect the considered reply after the work has already started, and make
  revising cheap rather than making the user get it right the first time.
