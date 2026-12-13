# Football Result Oracle — GenLayer Intelligent Contract

A GenLayer Intelligent Contract that verifies a football match result from a
public web page using validator consensus over web access + LLM extraction,
then grades predictions against the verified score.

## How it works

1. `register_match(home_team, away_team, source_url)` — register a match with
   a public source page (e.g. BBC Sport, ESPN, Flashscore match page).
2. `resolve(match_id)` — validators fetch the page (`gl.nondet.web.render`),
   an LLM extracts the final score as strict JSON (`gl.nondet.exec_prompt`),
   and `gl.eq_principle.strict_eq` ensures consensus before the result is
   stored on-chain. Unfinished matches resolve as `not_finished`.
3. `get_match(match_id)` — read the stored record.
4. `check_prediction(match_id, pred_home, pred_away)` — returns
   `exact_score`, `correct_outcome`, `wrong`, or `unresolved`.

## Why GenLayer

Traditional oracles need trusted data feeds. This contract lets any public
match page be the source: subjective web content is turned into an objective
on-chain fact through Optimistic Democracy — validators independently fetch
and interpret the page, and only agree when their extractions match exactly.

## Contract

- `football_result_oracle.py` — the Intelligent Contract (Python, GenVM)
- Deployed on GenLayer Studio (studionet) for the GenLayer Portal Builder
  contribution. Contract address and test transactions are documented in the
  Portal submission.

## Use cases

- Trustless settlement for prediction games and friendly wagers
- Verified results feed for fantasy / fan apps
- Auditable score archive anchored to public sources
