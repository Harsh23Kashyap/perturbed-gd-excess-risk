# UI spec: perturbed-objective gradient descent, measured cost of the noise

## Audience and job

A reader in private optimization (the paper's authors, a student in the group, an admissions reader with a math background). In one screen they should learn the question, the paper's printed term, how far the measured excess risk sat from it, and that a second-order term matched. Then they open one case, read its evidence, compare it with a second case and export the pair.

## Direction

- Product: a one-off study page that sets the paper's printed excess-risk term next to our measurement of it.
- Character: exact, marked-up, unhurried.
- World: a printer's proof of a theorem. Black text on off-white stock, with magenta proof marks where the measurement disagrees with the print.
- Moment: the one measured chart, where the magenta marks carry the measurement and the neutral marks carry the paper's term.
- Signature: a magenta proof bracket that spans the gap between the paper's term and the measured value. It appears in the chart rows at mu = 0.01 and once beside the first-screen finding.

## Type pairing

Iowan Old Style (system on macOS and iOS; fallback Palatino, Georgia, serif) for headings and body. Gill Sans (fallback Seravek, system sans) for labels and controls. Menlo (fallback ui-monospace) for figures, with tabular numbers. Headings at weight 500, never above 600. Body 1.0625rem, line height 1.6, measure capped at 68ch.

## Palette with contrast

Light: paper #fbfaf6, ink #23211c, muted ink #5a564c, hairline #d9d4c7, accent magenta #c000b8, band fill #f1e3ef.
Dark: paper #1a1917, ink #ece8de, muted ink #b4ae9f, hairline #45413a, accent magenta #f07ae9, band fill #3a2638.
Ratios are measured by `prt contrast` on website/palette.json; every text pair is at least 4.5, every line pair at least 3.

## Spacing

4px grid. Steps 8, 16, 24, 32, 48. Section top margin 48, heading bottom 8, card padding 24 (compact panels 16).

## Layout archetype

Printer's proof split. On wide screens the first screen is two columns: left the question and the paper's printed term, right our proof marks (the finding, the control, the saved example and the action). Below, one application panel and one chart, then disclosures. Under 56rem everything is one column in reading order.

## Signature visualisation

Dot and interval rows, one per measured cell (2 spectra x 3 values of mu). x is a ratio to a prediction. Magenta dot and whisker: measured over the second-order prediction (Q) with its 95 percent bootstrap interval. Ink ring: measured over the paper's term d sigma^2/(2 mu), shown only where the sealed control reported it. A shaded band marks the pre-stated [0.9, 1.1] acceptance range. Where the ink ring sits far left of the magenta dot, a magenta bracket joins them. The chart is SVG with a text table fallback in a disclosure.

## Control states

Radio cards for the case (idle, hover on fine pointers, checked with a 2px accent left rule and bold label, focus ring 3px accent). A select for the comparison case. Buttons: primary (ink fill, paper text), secondary (hairline border). Disabled state for Pause when not playing. Loading uses aria-busy with a text line; errors show a sentence and a Retry button.

## Motion

One finite walk-through: "Step through the 6 cases" selects each case for 1.2 s, then stops. User-started, Pause button, stops on hidden tabs, and under reduced motion the button is hidden and the static table is the path. No other animation; colour changes on hover only.

## Copy tone

Plain declarative sentences, numbers with denominators, settings named in headings (spectrum and mu). No exclamation marks, no hype, sentence case labels.

## References used

- Printed proof sheets with magenta correction marks: decided the accent and that richness lives only in the marks.
- Forest-plot convention from meta-analysis: decided dot and whisker rows with a reference line instead of bars.
- Unslop signs list (Damir Sokolovsky, CC BY 4.0): ruled out gradients, uppercase eyebrows, equal card rows and glow; one accent used in two places.
- The paper's own notation (Theorem 4.10): decided that formulas are written in the paper's symbols with a plain-words gloss next to them.
