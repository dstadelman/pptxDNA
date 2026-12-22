# Beat rubric, version 1

Used to score 29 McKinsey decks and 8 sales decks. Known problems: `promised_land` is too strict (Raskin only asks for a tease), `gifts` is too easy, and customer quotes are not covered. [core.md](core.md) has the revised rules, which have not been used for scoring yet.

Judge what the slides show, not what a presenter might have said or what you can infer. Default to `absent`.

- `clear`: at least one slide has this as its main point
- `partial`: it is said, but only in passing on a slide about something else
- `absent`: not said

| beat | counts | does not count |
| --- | --- | --- |
| `change` | Something is different now from before, and it matters to this audience | Static background, market size with no shift, project scope |
| `stakes_bad` | What is lost or goes wrong if nothing is done or some fail to adapt | A bad current statistic with no consequence |
| `stakes_good` | Who wins or what is gained by those who act | A generic claim that the topic is important |
| `promised_land` | A picture of the desirable end state for the audience: what life looks like once it has worked | The plan or recommendation itself, a list of actions, a bare forecast |
| `gifts` | Actions, features or levers offered as the way past named obstacles, or to a named outcome | A list of actions tied to nothing |
| `evidence_case` | A real, named or described case, pilot or demo showing that it worked | Illustrations, hypothetical examples, cases that show only the problem |
| `evidence_data` | Data showing that the proposed way works or pays off | Data describing the market or the problem |

Output, tab separated, no header, seven lines per deck in the order above:

deck (D01) <TAB> beat <TAB> clear|partial|absent <TAB> first slide where it reaches that level (blank if absent) <TAB> exact quote of 4-15 consecutive words copied from that slide (blank if absent)
