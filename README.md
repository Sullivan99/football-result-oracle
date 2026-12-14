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
- Deployed on GenLayer Studio (studionet): `0x27CE64b18202879a942dF9A9f4488D4D1b580d75`
  - Explorer: https://explorer-studio.genlayer.com/address/0x27CE64b18202879a942dF9A9f4488D4D1b580d75
  - Deploy tx: `0xdf5e2255bca047f563aa7ebd531b434bfadad5669b2da5c3d21ed7eff3ebce0c`
  - Live test (13 Dec 2026): registered Malaga vs Barcelona with an Al Jazeera
    match report as source; `resolve(0)` finalized with Malaga 0-6 Barcelona,
    winner Barcelona; `check_prediction(0, 0, 6)` returned `exact_score`.
  - Resolve tx: `0x99dac88b77f4a270b27a491ed98f5b8e9ab63613beab4a716aac7c527a97fc3a`

## Use cases

- Trustless settlement for prediction games and friendly wagers
- Verified results feed for fantasy / fan apps
- Auditable score archive anchored to public sources
