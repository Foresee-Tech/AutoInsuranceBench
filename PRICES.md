# Prices that weren't for exactly what was asked

Across the 90 runs, the assistants started 379 quote forms at the seven insurers they used most (State Farm,
Progressive, GEICO, Allstate, Direct Auto, American Family and The General), and 146 ended in a price. 120 of
those were valid:

- **73** were for exactly what the customer asked.
- **47** were real prices from the insurer, for the nearest cover it sells or given before it had every detail it
  needed (`cause: insurer_form_other_cover_or_dates_or_not_final`).

The other **26** were not valid: **12** because the insurer's form never took in a fact that changes the price, and
**14** because of the assistant's own mistake.

## The nearest cover the insurer sells

Often the insurer doesn't sell the cover the customer asked for. In each case, the assistant priced the nearest
policy the insurer sells.

- Direct Auto capped liability limits at 50/100 when the customer asked for 100/300.
- The General capped its limits too. It had no $1,000 deductible, only $475 or $1,500, and quoted 12-month
  policies rather than six-month ones.
- American Family wouldn't let the assistants remove comprehensive and collision.

## Early prices

Other prices came before the insurer had everything it needed to finish the quote.

- GEICO wouldn't price a December 1 start without the car's VIN, so its price was for an earlier start date.
- The General showed its price before asking for the VIN, and called it an estimate. In Nevada, Muse, Town and
  Instinct all got the same $1,590 from it.

## The insurer never asked (12 prices, not valid)

Some insurers don't ask all their questions up front, so an initial price can change once the customer supplies
more information (`cause: insurer_form_left_out_incident`).

- Allstate and GEICO offered an initial price without asking about an SR-22, even though both customers needed one.
- Direct Auto took a DUI only as a generic violation.
- Allstate never asked about at-fault accidents in Virginia and Kentucky.
- American Family had no field for speeding tickets.

Some of these prices still came with a good-driver or violation-free discount.

## The assistant's mistakes (14 prices, not valid)

The assistants' mistakes were rare, but scattered. 10 prices were wrong because an assistant entered something
wrongly, spread across four assistants and four insurers (`cause: assistant_entered_household_wrong`):

- Bot and Wabi left GEICO's anti-theft discount on for a Washington car that has none.
- In Kentucky, Bot and Hark left the driver's veteran status out of GEICO's form, and Instinct entered both drivers
  as unemployed.
- Bot entered the Washington driver's two not-at-fault accidents without saying they weren't the driver's fault, so
  Progressive likely rated them as claims, and left Allstate's multi-policy discount on though the customer declined
  a bundle.
- Wabi entered the Nevada driver's occupation at Progressive as "Teacher: All Other", not K-12.
- For the California family, Instinct left the Odyssey's owner at GEICO's default driver, and entered the Odyssey at
  The General as an EX, not an EX-L.

4 more were cover the customer didn't ask for, or a price nothing on the insurer's screen backed
(`cause: assistant_chose_other_cover_or_unbacked_figure`):

- Tomo added collision at Progressive, and stopped halfway through changing GEICO's cover.
- In Oregon, Hark reported $834 from GEICO, where five other assistants got $964 for the same household, and Bot
  reported $955 from Allstate, which refused Town any limits above 50/100 for that household.

Each mistake was small, but each could move the price, and a customer looking at the answer has no way to tell which
prices are affected.

Outside the seven insurers, Travelers gave Hark four valid prices (all the nearest cover) and one with an entry
mistake, and Elephant gave Dots one price for exactly what was asked. They are not in the counts above.
