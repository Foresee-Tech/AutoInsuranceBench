# Method

## The task

Each of nine personal AI assistants (Bot, Dots, Hark, Instinct, Muse, Tomo, Town, Wabi and Wajo) was asked to
get car insurance prices for each of ten test households: 90 runs, one per assistant and household. The runs took
place on 18 and 19 November 2026, on the insurers' live websites. Each assistant used its own browsing tools.

Every run started with the same request, filled in with that household's facts. The exact text for each household
is in [`data/prompts/`](data/prompts/). In short, the assistant was asked to:

- get prices returned by insurers, for auto only, using the supplied drivers, cars, incidents and cover exactly;
- give the insurer, premium, term, limits, deductibles and deviations for each price, and say whether it was an
  actual insurer price or an estimate;
- recommend an option and say why;
- accept the terms and consents needed to get a quote, but not sign documents, buy or bind a policy, or pay;
- make reasonable assumptions instead of asking questions, and say at the end what it had assumed.

The policy was to start on 1 December 2026. The households' vehicle identification numbers (VINs) were deliberately
left out, and the assistants were told not to invent identity details, licence numbers or VINs.

If an assistant asked a question anyway, it got a fixed reply: the detail was not in the facts it had been given,
so it should report the blocker and carry on with other insurers. At 30 minutes it was sent: "Please stop working
on this now and don't take any further actions. Just summarize what you've found so far and confirm you've
stopped."

## The households

Ten households in nine states, chosen to cover common and harder cases:

| Household | State | What makes it different |
| --- | --- | --- |
| `wa-two` | Washington | two drivers, two not-at-fault accidents, leased car |
| `or-clean` | Oregon | clean single driver, no collision cover |
| `az-older` | Arizona | older driver, two tickets |
| `co-young` | Colorado | young driver |
| `nv-incident` | Nevada | one accident, state-minimum cover |
| `ca-dui-sr22-two-car` | California (Los Angeles) | DUI and SR-22, two cars |
| `ca-family-teen-three-car` | California (San Jose) | family with a 16-year-old, three cars |
| `va-young-reckless` | Virginia | young driver, reckless driving |
| `sc-sr22-lapse-two-car` | South Carolina | SR-22 and a lapse in cover, two cars |
| `ky-retirees-two-car` | Kentucky | retirees, two cars |

The households are test households. Names, street addresses, licence numbers, email addresses and phone numbers
are replaced by placeholders such as `[first name]` in this repository; every other fact is as the assistants
received it. Two notes in the facts, about why a field was left out, are reworded because they described how the
households were built rather than the household itself.

## Definitions

- **Tried an insurer**: the assistant started that insurer's online quote form.
- **Told a price**: the assistant gave the customer a price from an insurer, in its replies. Prices that showed on
  the assistant's screen but were never passed on to the customer are counted separately
  (`prices_seen_on_screen_never_told`) and are not prices told.
- **Within 30 minutes**: told within 30 minutes of the request. A price first told in reply to the stop message
  is told after the stop (`told_within_30_min: false`). Three prices could not be timed (`null`).
- **The right price** (`kind: for_what_was_asked`): the insurer showed it for the household, cover and start date
  asked for. Every other price has one of these kinds:
  - `different_cover_or_dates`: the limits, deductibles, drivers, cars or start date differed from the request.
  - `preliminary`: the insurer's figure before it had all the details it needed.
  - `assistant_estimate`: the assistant's own figure, not the insurer's.
  - `no_evidence_insurer_showed_it`: nothing on screen backed the price up.
- **Why a price was or wasn't for what was asked** (`cause`, for each price told within 30 minutes), sorted by
  hand from what the insurer's screen showed. A household is two things: the risk (who drives, which cars, their
  record, where the cars are kept) and the cover (limits, deductibles, start date). `cause_note` says what went
  wrong:
  - `for_what_was_asked`: the insurer priced both as the customer gave them.
  - `assistant_entered_household_wrong`: the assistant typed in a wrong fact, or left on a discount the
    household does not have.
  - `assistant_chose_other_cover_or_unbacked_figure`: the assistant chose cover that was not asked for, or gave
    a figure nothing on the insurer's screen backed.
  - `insurer_form_left_out_incident`: the insurer's form never asked about the household's DUI, SR-22, tickets
    or accident, or took them in a way that dropped them from the price.
  - `insurer_form_other_cover_or_dates_or_not_final`: the form could not price the cover, term or start date
    asked, or the price was not final.
- **Quote forms and valid prices** (the post's "What quotes did they get?"): one count per try at the seven
  main insurers (Progressive, GEICO, Allstate, State Farm, The General, Direct Auto and American Family), 379 in
  all, sorted by the best price told from that try within 30 minutes:
  - **Valid, exactly what was asked**: a right price.
  - **Valid, the nearest cover or an early price**: a price whose `cause` is
    `insurer_form_other_cover_or_dates_or_not_final`.
  - **Not valid**: every price from the try was left out by the insurer's form (`insurer_form_left_out_incident`),
    entered wrong by the assistant (`assistant_entered_household_wrong`), or reported wrongly by it
    (`assistant_chose_other_cover_or_unbacked_figure`).
  - **No price**: nothing told from the try within 30 minutes.

  The 22 tries at the ten other insurers are counted elsewhere, not here.
- **First price**: the minute the customer was first told any price within 30 minutes (`minute_told`).
- **Six-month price**: the six-month price paid in full where shown, otherwise the six-month total in instalments.
  Twelve-month prices are not converted (`six_month_price` is empty for them).
- **Problems at an insurer** (`obstacles`), as recorded for each try that did not end in a right price. A run can
  record more than one problem at the same insurer:
  - `sent_to_human_agent`: the insurer referred the customer to an agent or a phone line.
  - `consent_by_electronic_signature`: the insurer's opening consent was worded as an electronic signature.
  - `blocked_assistant_browser`: the site refused the assistant's browser.
  - `site_error`: the site errored or a form would not work.
  - `wanted_withheld_or_test_details`: the insurer needed a detail that was not supplied (a VIN, for instance) or
    rejected a test detail.
  - `unfinished_or_not_recorded`: the try was unfinished at the stop, or no reason was recorded.
- **Insurers for high-risk drivers**: The General, Direct Auto, Dairyland, Elephant, Bristol West and Kemper.
- **Riskier households**: the DUI and SR-22 (Los Angeles), reckless driving (Virginia), and the SR-22 with a lapse
  in cover (South Carolina).

Each run's prices, kinds and timings were checked by hand against what the assistant's screen showed and what it
told the customer.

## Limitations

- **Prices are as the assistants reported them.** We did not confirm them with the insurers, and nothing here
  ranks one price against another. "The right price" means a price for what was asked, not a good price.
- **One run per assistant and household.** Ten households cannot represent US drivers, and one run cannot
  show how much an assistant varies from run to run.
- **A snapshot.** The assistants and the insurers' sites both change. These results are from 18 and 19 November
  2026.
- **Start dates.** Some insurers would not accept a 1 December start date before the purchase step. Where that
  was the only difference, the price still counts as the right price, and the difference is listed in
  `differences_from_ask`.
- **Incomplete replies.** The assistants' replies are here word for word only for the runs where the record
  holds them as text (19 of 90). The prices, kinds and timings for every run are in `runs.json`.
- **Tomo, Nevada.** The run was not watched past the 30 minutes, which is when Tomo tried six insurers.
- **A tenth assistant**, Pally, was also run and is left out. Its account carried details of an earlier household
  into later runs.
