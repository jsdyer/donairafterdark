# Donair After Dark

[Compare Halifax pickup options](https://coolcode.ca/donairafterdark/) · [CoolCode](https://coolcode.ca/)

<!-- coolcode:guide -->
Try Saturday at 12:45 a.m. to see Friday’s hours carry past midnight at Tony’s and Metro Pizza. Compare two entry-size donairs with the smallest extra sauce, or request exactly 4 oz to see which menus publish that portion. Choose a community and an order budget, or use the $15 guide to see the largest listed size you can buy with tax. Save your usual on this device. Switch to Clam Counter with the same pickup time to compare clams and chips. Two Tasty Pizza orders at the recorded price come to $34.09 with estimated tax. Check the portions, call for market prices and save your clam comparison separately.
<!-- /coolcode:guide -->

The offline build publishes a source-linked menu comparison in the initial HTML from the same reviewed prices as the planner. Each row carries its own review date.

## Clams and chips

[Clam Counter](https://coolcode.ca/donairafterdark/clamcounter/) covers 11 dishes at nine restaurants. Compare stated portions and sides, narrow the list by clam type and add a current counter quote. A market price stays unknown. [See the menus, review dates and instructions](merged/clamcounter/README.md).

Both pages use the same Halifax clock and cents-based subtotal and tax calculation in `web/pickup.mjs`. Use the time link beside the pickup controls to carry just the date and time in the URL fragment. Each dish keeps its own portions and preferences. The usual donair order, clam favourites and saved comparisons retain their original browser storage keys. Imported comparisons keep their recorded prices and dates.

The source under `merged/clamcounter/` was imported from [Clam Counter at 0d778b9](https://github.com/jsdyer/clamcounter/tree/0d778b90ff0f98e6d9578cf3c4a0124ba358b631). Both pages now build and publish together.

## Ordering

Compare eleven pickup addresses across six businesses in Halifax, Dartmouth, Bedford and Lower Sackville by Halifax date and time. The default basket of two entry-size plain donairs and one smallest extra sauce costs $17.27 on the shared PZZA.CO menu, $19.08 at each King of Donair branch, $20.60 at Tony’s, $21.85 at Metro and $22.75 at Zesty before tax. King of Donair sells a 2 oz portion and Zesty sells 4 oz. Burnside Pizzeria has no verified price for a separate sauce cup. Both Tony’s and Metro name their small cups without specifying a volume. Each branch links its published menu, source for weekly hours, telephone number and map.

Choose entry, medium or large donairs and up to twelve extra sauces. “Next size up” picks the shop’s second listed sauce portion. An exact 4 oz order is unpriced wherever a matching portion cannot be verified. Prices use integer Canadian cents. Nova Scotia’s 14% HST estimate rounds once on the basket subtotal. The planner supports dates from April 1, 2025, when that rate took effect. It applies the published snapshot and weekly hours to the date selected. It does not reconstruct earlier menus, predict future prices or account for holiday changes. [CRA rate table](https://www.canada.ca/en/revenue-agency/services/tax/businesses/topics/gst-hst-businesses/charge-collect-which-rate.html)

Opening times are inclusive and closing times exclusive. After midnight the app also considers the preceding day’s shift. Unknown hours are a separate result group. At Metro, Sunday lists a 4 p.m. opening without a closing time. Its Sunday evening and subsequent early Monday hours therefore need a call. The two King of Donair branch entries each link the same 2024 PDF and omit counter hours. Delivery-platform hours can differ.

## Sources and dates

- [King of Donair branches](https://www.kingofdonair.ca/order-online-choose-a-location/) and the [linked menu](https://www.kingofdonair.ca/wp-content/user_files/2024/10/24-KOD-MENU-WEB.pdf). Page 1 prices original donairs and page 3 prices sauce. The PDF creation metadata gives October 28, 2024.
- [Tony’s menu and weekly hours](https://www.tonysdonair.com/donairs) for 2390 Robie Street.
- [Zesty donair menu](https://zestypizza.ca/menu/donairs) and [weekly hours](https://zestypizza.ca/) for 477 Herring Cove Road. The source’s medium cup has an ambiguous printed volume.
- [Metro Pizza menu](https://metropizzahalifax.ca/menu) and its [contact page with expandable hours](https://metropizzahalifax.ca/contact-us) for 6021 Lady Hammond Road.

- [PZZA.CO donair menu](https://pzzaco.ca/donairs/) and [branch directory](https://pzzaco.ca/contact-us/). Five local branches share the public menu. The contact page gives just one schedule for all five addresses, so the planner asks the reader to confirm hours with their branch.
- [Burnside Pizzeria donair menu](https://burnsidepizza.ca/menu/) and [counter contact and hours](https://burnsidepizza.ca/contact-us/) for Dartmouth.

[See what $15 buys with tax](https://coolcode.ca/donairafterdark/donairs-under-15/). This guide builds directly from the same prices as the planner. Its links prefill the community, size and budget. The planner budget applies to the full basket and follows the tax checkbox. When sauce is unpriced, the budget summary counts that order separately.

Undated HTML menus retain an unknown menu date. The separate branch review dates record the last manual check against posted sources. The catalogue probe reports the oldest branch review date and the branch count. Inputs stay in the browser. Saving a usual basket writes only the chosen quantities, sizes and tax preference to local storage. Source, call and map links open the corresponding external service.

## Reviewing both menus

[Review shop menu changes](.github/workflows/watch.yml) runs on Mondays at 15:37 UTC and supports manual dispatch. It compares the posted menu sections, PDFs, images and hours with reviewed fingerprints. Look in the run summary and the **Review Halifax menu sources** issue for the affected restaurants. A changed menu or read failure requires human review. The weekly run can update only Clam Counter’s source check status. It never changes prices, portions, fingerprints or manual review dates.

A failed clam resource keeps the previous complete check time and shows an error alongside the reviewed menu. A malformed report, failed build or failing test stops publication. A failed fetch on either menu or a changed donair fingerprint flags the workflow after the validated status has deployed. A changed clam source also appears beside the affected restaurant. The standalone [Pages workflow](.github/workflows/pages.yml) publishes both saved menus offline on pushes to main or manual dispatch.

1. Inspect the listed restaurant sources. Check every branch sharing the changed menu, plus dish, channel, portions, hours and any stated menu date.
2. For donairs, edit the affected records in `web/data/shops.json`. In `web/data/status.json`, record the oldest branch check and total number of branches. Accept only the source you reviewed, for example `python3 scripts/watch.py --source zesty-menu --accept-reviewed`.
3. For clams, edit `merged/clamcounter/web/data/catalogue.json`. Follow the [restaurant review instructions](merged/clamcounter/README.md#source-change-monitoring) to accept the changed evidence for that restaurant with the actual review date.
4. From the repository root run `python3 scripts/review_menus.py --validate` for offline coverage checks. Running it without options contacts both sets of sources and writes the clam status locally. Inspect that diff before committing. Omit the source selector on an acceptance command only after reviewing the entire set.
5. In both the root and `merged/clamcounter/`, run `node --test tests/*.test.mjs` and `python3 -m unittest discover -s tests -v`. Run `python3 scripts/build.py` at the root to build both pages. Install `tests/browser-requirements.txt` and Playwright Chromium, then run `python3 tests/browser_smoke.py` in each directory. Set `CHROMIUM_PATH` to use an existing Chromium executable. After deployment, recheck the sources and close the issue when all outstanding items are resolved.

The app builds offline. The cropped menu photograph by Paulo O is distributed under [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/). [Original photograph](https://commons.wikimedia.org/wiki/File:Donair_(47003391564).jpg). Archivo Black is distributed under the SIL Open Font License included in `web/assets/archivo-license.txt`.

<!-- schedule-reliability -->
## Schedule reliability

GitHub Actions schedules menu checks through [watch.yml](.github/workflows/watch.yml). GitHub can disable public schedules after 60 days of inactivity. The weekly [schedule guard](.github/workflows/schedule-guard.yml) asks GitHub to keep the listed workflows and the guard itself enabled. It can restore workflows disabled for inactivity, respects manual disables and never collects data.

The [CoolCode VPS watchdog](https://github.com/jsdyer/jsdyer.github.io/tree/main/services/refresh-watchdog) checks the central registry every five minutes. With GitHub App access, it can request an overdue run through GitHub Actions after a grace period. Check the [run history](https://github.com/jsdyer/donairafterdark/actions) and [review issues](https://github.com/jsdyer/donairafterdark/issues). Prices are reviewed manually. The watchdog does not publish menu changes.
<!-- /schedule-reliability -->
