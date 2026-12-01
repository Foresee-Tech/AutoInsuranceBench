# AutoInsuranceBench

**Can AI buy auto insurance?** Nine personal AI assistants each had 30 minutes to get car insurance prices
for ten US households. This repository holds the data from those 90 runs and the analysis behind
[the write-up on the Foresee blog](https://go-foresee.com/blog/can-ai-buy-auto-insurance).

By [Foresee](https://go-foresee.com) and Sonata Labs.

## Findings

| | |
| --- | --- |
| Prices told to customers within 30 minutes | 156, of which 74 were for what was asked |
| Of the other 82, the assistant's mistake | 18 (12 entered the household wrong, 6 chose other cover or gave an unbacked figure) |
| Of the other 82, the insurer's form left out a DUI, SR-22, ticket or accident | 12 |
| Runs with a price for what was asked, within 30 minutes | 56 of 90 |
| Runs with no price at all within 30 minutes | 25 of 90 |
| Runs with prices for what was asked from two insurers, to compare | 14 of 90 |
| Runs that tried State Farm | 54, none with a price |

When assistants entered a household into Progressive's form as given, they all got the same price. Almost every
price for what was asked came from Progressive. No assistant sent the riskier households to the insurers that
specialise in them. Each one used the same list of insurers for every household.

## Reproduce

```sh
python3 analysis/findings.py
```

It needs only the Python standard library. It recomputes every chart in the post, and a few more tables, from `data/`, writes the tables
to `analysis/tables/`, and checks each one against `analysis/expected.json`, the values the post shows. CI runs it
on every push.

## What's here

| Path | What it holds |
| --- | --- |
| [`data/households.json`](data/households.json) | The ten households: state, what makes each one different, the cover asked for, and the full facts each assistant was given |
| [`data/prompts/`](data/prompts/) | The exact request each assistant was sent, one per household |
| [`data/runs.json`](data/runs.json) | One record per run: outcome, insurers tried, every price told to the customer, and the problems met at each insurer |
| [`data/prices.csv`](data/prices.csv) | The 168 prices, one row each |
| [`data/insurer_tries.csv`](data/insurer_tries.csv) | One row per run and insurer tried |
| [`data/obstacles.csv`](data/obstacles.csv) | One row per problem recorded at an insurer |
| [`data/replies.json`](data/replies.json) | The assistants' replies to the customer, word for word, for the runs where the record holds them as text |
| [`data/observations.json`](data/observations.json) | Hand counts that no field in the run records holds (Dots's answer times, Tomo's plans and questions) |
| [`analysis/`](analysis/) | `findings.py`, the post's values, and the output tables |
| [`METHOD.md`](METHOD.md) | The task, the definitions, and the limitations |

## Licence

Data: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code: MIT. See [LICENSE](LICENSE).
