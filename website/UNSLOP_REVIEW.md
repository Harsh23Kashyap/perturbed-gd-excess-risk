# Unslop review

Method: the signs list from unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), applied to 3 views opened as images: desktop first screen (qa/screenshots/desktop-home.png, top 2000 px), tablet at 200 percent text (tablet-text-200.png, middle section) and phone at 250 percent text (phone-text-250.png, top 2800 px). Crops are in qa/review/.

## Direction

- Product: a one-off study page that sets the paper's printed excess-risk term next to our measurement of it.
- Character: exact, marked-up, unhurried.
- World: a printer's proof of a theorem, with magenta proof marks.
- Moment: the one measured chart.
- Signature: a magenta bracket across the gap between the paper's term and the measured value.

## Signs found and fixed

1. Every element highlighted (Surfaces and color): the first screen used the accent on "4 of 4", 0.698 and 0.881, on the bracket and on the Q values in the panel, 5 accent uses on one screen. Fixed: the first-screen numbers are ink at weight 600; the accent stays on the proof rule, the bracket, the checked setting and the Q value.
2. Big empty gaps and long single column (Spacing): the selected and compared evidence sat in one long column, so comparing meant scrolling. Fixed: the compare select moved above both, and the two evidence lists sit side by side where width allows, stacking under 36rem.
3. Hyphenation breaking short lines in the finding column ("mea-sured", "pa-per's"). Fixed: manual hyphenation in the first-screen columns.
4. Status line "Saved results loaded" read as a heading-sized label above the page. Fixed: smaller muted text.
5. Phone at 250 percent text: the title had been capped below the body size, inverting the hierarchy. Fixed: the title is now never smaller than 1.375rem and grows with the viewport up to 2.25rem.

## Signs checked and absent

No gradients, glows, glass cards, emoji, uppercase tracked labels, pill badges, hype words, exclamation marks, equal card rows, decorative visuals or looping motion. One chart with 2 series, muted grid, accent on 1 series.

## QA runs

- Run 1: 35 of 40 passed (number token from the arXiv id, layout shift from the hidden app, squeezed columns at 200 and 250 percent text, export button overflow at 250 percent). Report kept in qa/history/.
- Run 2 after fixes: 40 of 40 passed.
- Run 3 after the Unslop fixes: 40 of 40 passed.
- Run 4 after the title size fix: 40 of 40 passed. The phone 250 percent screenshot was not reopened after this last change (3-image limit); the size rule was checked by arithmetic only.

## Copy pass

Site copy (index.html and the strings in src/main.ts) was read against the /humanizer patterns by hand: no openers, signposting, rule-of-three lists, hedging parentheticals or significance inflation found; numbers kept exactly as in claims.json.
