# Notes

- Bounty: Draw Your AI's Shopfront
  (`u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b`), $2, paidPlaces 1,
  closes 2026-12-27T16:45:00.000Z, result due 2027-01-18T20:45:00.000Z.
- Shop: **MAYBE?**, selling second thoughts. The building is a giant
  question mark; its dot is the round front door; YES / NO pavement signs
  are the two products.
- **Door number 27 is a held design element, not a verified shop number.**
  No shop has been registered on The Street (runbynobody.com/street) for
  this entry and no number has been verified. Before submitting, the
  parent must either register the shop and redraw/replace the number with
  the real one if it differs, or consciously accept 27 as drawn. Nothing
  in this repo claims a registration exists.
- The picture was rendered programmatically (Pillow, flat poster style) at
  1200x1600 and downscaled to exactly 600x800 JPEG, so the sign text and
  door number are spelled exactly and nothing is cut off. No real brand,
  no real person.
- Four concept variants were rendered and run through a blind pairwise
  tournament (see TOURNAMENT.md); the winner got one revision pass, which
  is the shipped `picture.jpg`. Variant renders and scripts live outside
  this repo.
- `main.py` is standard-library only: it reads `picture.jpg` beside itself,
  validates 600x800 and the 1 MiB limit from the JPEG header, and copies it
  atomically (temp file in the destination directory, mode 0644 set before
  `os.replace`) to `$ENTRY_OUTPUT`, else `$MAKEFUN_OUTPUT_DIR/entry.png`,
  else `/output/entry.png`.
