"""The "Ivy Hoops Report" look (redesign decided by Jason, 2026-12-10).

Light only: cream paper, black ink, ivy green. One classic serif wordmark,
drawn as SVG outlines so no web font is downloaded; everything else uses the
reader's own fonts, serif for what you read as prose and sans for what you
scan. Section heads are a bold label under one thin black rule; the take is a
green margin rule; the desktop page is one centred ~720px column.

This is an override layer: build_ivy_pages.py appends REPORT_CSS after its
own SITE_CSS only when config.REDESIGN is on, so with it off the pages are
byte-for-byte what they were. Nothing here touches core/ (the WNBA and WWC
sites share its tokens).

NAMEPLATE_SVG is "Ivy Hoops Report" set in Libre Baskerville Bold (SIL Open
Font License 1.1, Impallari Type), kerned with HarfBuzz, tracking -10, and
converted to outlines with fontTools: about 7 KB, about 2.5 KB gzipped. The
fill comes from CSS (the accent green).
"""

#: Light-only greens and greys. The dark site's accent (#5FC98E) is too pale
#: on cream; #2d7a4c is the same ivy green at ~5:1 on the paper.
PAPER, INK, MUTED, HAIR, IVY_GREEN = "#f6f2e8", "#1c1a16", "#736c60", "#d6cdbb", "#2d7a4c"

NAMEPLATE_SVG = (
    '<svg aria-hidden="true" focusable="false" viewBox="0 -770 9056 1030"><g transform="scale(1,-1)"><path transform="translate(0 0)" d="M36 0V40Q81 42 103.5 52.0Q126 62 133.5 92.0Q141 122 141 184V586Q141 643 134.5 673.0Q128 703 107.5 715.5Q87 728 46 730V770H383V730Q342 728 321.5 715.5Q301 703 294.5 673.0Q288 643 288 586V184Q288 122 295.5 92.0Q303 62 325.5 52.0Q348 42 393 40V0Z"/><path transform="translate(388 0)" d="M259 -10 101 401Q86 440 73.5 459.0Q61 478 45.5 484.0Q30 490 7 490V530H306V490Q273 490 257.5 486.5Q242 483 237.5 475.5Q233 468 233 457Q233 444 238.0 427.0Q243 410 250 393L345 131H349L456 392Q463 409 467.0 422.5Q471 436 471 447Q471 469 456.0 479.0Q441 489 403 490V530H624V490Q610 490 597.5 486.5Q585 483 574 473Q568 468 562.0 459.5Q556 451 550.0 440.0Q544 429 537 414L350 -10Z"/><path transform="translate(1002 0)" d="M516 323 287 -157Q266 -201 223.0 -230.5Q180 -260 136 -260Q103 -260 83.0 -244.0Q63 -228 63 -201Q63 -176 80.5 -162.0Q98 -148 137 -145Q183 -141 211.0 -127.0Q239 -113 252 -89L279 -37L102 401Q87 440 75.5 458.5Q64 477 49.0 483.0Q34 489 8 490V530H311V490Q272 490 256.5 482.5Q241 475 241 455Q241 448 243.5 437.0Q246 426 250 415L352 123H356L442 318Q460 360 469.5 383.5Q479 407 482.5 421.0Q486 435 486 446Q486 472 471.5 481.0Q457 490 413 490V530H654V490Q635 490 620.5 484.5Q606 479 592.0 462.0Q578 445 560.0 412.0Q542 379 516 323Z"/><path transform="translate(1864 0)" d="M35 0V40Q80 42 102.5 50.5Q125 59 132.5 83.0Q140 107 140 154V616Q140 663 133.5 686.5Q127 710 107.0 719.0Q87 728 46 730V770H391V730Q346 729 324.0 719.5Q302 710 294.5 685.0Q287 660 287 609V425H658V616Q658 663 650.5 686.5Q643 710 620.5 719.0Q598 728 553 730V770H899V730Q859 729 839.0 719.5Q819 710 812.0 685.0Q805 660 805 609V161Q805 110 812.5 84.5Q820 59 842.5 50.5Q865 42 910 40V0H543V40Q592 42 616.5 50.5Q641 59 649.5 83.0Q658 107 658 154V363H287V161Q287 110 295.0 84.5Q303 59 327.5 50.5Q352 42 401 40V0Z"/><path transform="translate(2776 0)" d="M328 540Q388 540 441.0 520.0Q494 500 535.0 463.5Q576 427 599.5 377.5Q623 328 623 269Q623 208 599.5 157.0Q576 106 535.0 68.5Q494 31 441.0 10.5Q388 -10 328 -10Q269 -10 216.5 10.5Q164 31 123.5 68.5Q83 106 60.0 157.0Q37 208 37 269Q37 348 77.0 409.0Q117 470 183.0 505.0Q249 540 328 540ZM328 482Q288 482 257.5 455.0Q227 428 210.5 380.0Q194 332 194 268Q194 169 230.5 110.0Q267 51 328 51Q391 51 428.5 110.5Q466 170 466 268Q466 332 449.0 380.0Q432 428 401.0 455.0Q370 482 328 482Z"/><path transform="translate(3426 0)" d="M328 540Q388 540 441.0 520.0Q494 500 535.0 463.5Q576 427 599.5 377.5Q623 328 623 269Q623 208 599.5 157.0Q576 106 535.0 68.5Q494 31 441.0 10.5Q388 -10 328 -10Q269 -10 216.5 10.5Q164 31 123.5 68.5Q83 106 60.0 157.0Q37 208 37 269Q37 348 77.0 409.0Q117 470 183.0 505.0Q249 540 328 540ZM328 482Q288 482 257.5 455.0Q227 428 210.5 380.0Q194 332 194 268Q194 169 230.5 110.0Q267 51 328 51Q391 51 428.5 110.5Q466 170 466 268Q466 332 449.0 380.0Q432 428 401.0 455.0Q370 482 328 482Z"/><path transform="translate(4076 0)" d="M19 -250V-208Q55 -207 74.0 -197.5Q93 -188 99.5 -163.0Q106 -138 106 -90V282Q106 328 104.0 370.0Q102 412 99 428Q95 451 77.0 460.0Q59 469 17 469V508L218 536V465H222Q255 503 298.0 521.5Q341 540 394 540Q472 540 531.5 504.5Q591 469 625.0 407.0Q659 345 659 265Q659 186 625.0 123.5Q591 61 532.0 25.5Q473 -10 396 -10Q347 -10 310.5 6.0Q274 22 248 56H244V-83Q244 -136 252.5 -162.0Q261 -188 286.5 -197.0Q312 -206 364 -208V-250ZM388 56Q449 56 478.5 107.0Q508 158 508 263Q508 336 494.5 384.5Q481 433 454.5 458.0Q428 483 388 483Q356 483 327.0 469.0Q298 455 281 432Q265 410 255.5 375.0Q246 340 246 300V232Q246 198 255.0 167.0Q264 136 281 111Q300 84 327.0 70.0Q354 56 388 56Z"/><path transform="translate(4763 0)" d="M107 35 85 0H54V182H96Q113 111 145.0 77.5Q177 44 228 44Q265 44 285.5 59.5Q306 75 306 102Q306 121 295.0 138.5Q284 156 260.5 174.5Q237 193 200 213Q150 241 118.5 267.5Q87 294 72.5 323.0Q58 352 58 386Q58 431 79.5 466.0Q101 501 138.0 521.0Q175 541 221 541Q252 541 283.0 532.0Q314 523 336 507L354 531H380V380H341Q318 437 293.5 462.0Q269 487 234 487Q206 487 189.5 472.0Q173 457 173 432Q173 404 198.0 379.0Q223 354 279 324Q333 295 366.5 267.0Q400 239 415.0 209.0Q430 179 430 143Q430 74 380.5 32.0Q331 -10 248 -10Q205 -10 168.0 1.5Q131 13 107 35Z"/><path transform="translate(5475 0)" d="M695 577Q695 494 647.0 438.0Q599 382 494 363L726 97Q750 69 783.0 54.5Q816 40 850 40V0H613L365 304Q349 324 335.0 335.0Q321 346 309.5 350.5Q298 355 287 355V159Q287 110 297.0 84.0Q307 58 338.0 49.0Q369 40 432 40V0H35V40Q79 40 101.5 49.0Q124 58 132.0 82.5Q140 107 140 154V616Q140 663 133.5 686.5Q127 710 107.0 719.0Q87 728 46 730V770H392Q536 770 615.5 719.0Q695 668 695 577ZM287 697V415H352Q446 415 492.5 452.0Q539 489 539 572Q539 636 500.0 675.0Q461 714 392 714H305Q287 714 287 697Z"/><path transform="translate(6274 0)" d="M512 128 540 93Q449 -10 313 -10Q231 -10 169.0 24.0Q107 58 72.5 118.5Q38 179 38 258Q38 341 74.5 404.5Q111 468 176.0 504.0Q241 540 325 540Q431 540 490.0 482.5Q549 425 549 323Q549 307 544.0 303.5Q539 300 516 300H194Q192 295 191.0 287.0Q190 279 190 267Q190 202 209.5 154.5Q229 107 264.5 81.0Q300 55 348 55Q390 55 431.5 74.0Q473 93 512 128ZM201 356H346Q387 356 398.0 360.5Q409 365 409 382Q409 426 384.0 454.0Q359 482 321 482Q278 482 244.5 446.5Q211 411 201 356Z"/><path transform="translate(6849 0)" d="M19 -250V-208Q55 -207 74.0 -197.5Q93 -188 99.5 -163.0Q106 -138 106 -90V282Q106 328 104.0 370.0Q102 412 99 428Q95 451 77.0 460.0Q59 469 17 469V508L218 536V465H222Q255 503 298.0 521.5Q341 540 394 540Q472 540 531.5 504.5Q591 469 625.0 407.0Q659 345 659 265Q659 186 625.0 123.5Q591 61 532.0 25.5Q473 -10 396 -10Q347 -10 310.5 6.0Q274 22 248 56H244V-83Q244 -136 252.5 -162.0Q261 -188 286.5 -197.0Q312 -206 364 -208V-250ZM388 56Q449 56 478.5 107.0Q508 158 508 263Q508 336 494.5 384.5Q481 433 454.5 458.0Q428 483 388 483Q356 483 327.0 469.0Q298 455 281 432Q265 410 255.5 375.0Q246 340 246 300V232Q246 198 255.0 167.0Q264 136 281 111Q300 84 327.0 70.0Q354 56 388 56Z"/><path transform="translate(7536 0)" d="M328 540Q388 540 441.0 520.0Q494 500 535.0 463.5Q576 427 599.5 377.5Q623 328 623 269Q623 208 599.5 157.0Q576 106 535.0 68.5Q494 31 441.0 10.5Q388 -10 328 -10Q269 -10 216.5 10.5Q164 31 123.5 68.5Q83 106 60.0 157.0Q37 208 37 269Q37 348 77.0 409.0Q117 470 183.0 505.0Q249 540 328 540ZM328 482Q288 482 257.5 455.0Q227 428 210.5 380.0Q194 332 194 268Q194 169 230.5 110.0Q267 51 328 51Q391 51 428.5 110.5Q466 170 466 268Q466 332 449.0 380.0Q432 428 401.0 455.0Q370 482 328 482Z"/><path transform="translate(8186 0)" d="M258 203V155Q258 104 265.0 79.5Q272 55 295.0 48.0Q318 41 364 40V0H30V40Q71 43 89.5 51.0Q108 59 113.5 83.0Q119 107 119 157V279Q119 341 115.5 378.5Q112 416 102.5 435.5Q93 455 74.5 461.5Q56 468 26 468V503L226 540L242 425H246Q273 478 317.0 509.0Q361 540 410 540Q448 540 472.0 521.0Q496 502 496 473Q496 441 477.5 419.0Q459 397 427 397Q407 397 392.5 407.0Q378 417 366.0 427.0Q354 437 340 437Q321 437 304.0 412.0Q287 387 276 345Q268 315 263.0 277.5Q258 240 258 203Z"/><path transform="translate(8674 0)" d="M98 475H25V520Q84 537 125.0 572.0Q166 607 186 651H237V530H352V475H237V168Q237 107 251.0 80.5Q265 54 296 54Q316 54 330.5 62.5Q345 71 355 90L376 61Q348 -10 244 -10Q175 -10 136.5 22.0Q98 54 98 112Z"/></g></svg>'
)


def report_css(sans, serif, mono):
    """The override layer, appended after SITE_CSS (same selectors win by
    order). Fonts are passed in so the stacks stay defined in one place."""
    return (_CSS.replace("$SANS", sans).replace("$SERIF", serif)
            .replace("$MONO", mono).replace("$PAPER", PAPER).replace("$INK", INK)
            .replace("$MUTED", MUTED).replace("$HAIR", HAIR)
            .replace("$IVY", IVY_GREEN))


_CSS = """\
  /* ── Ivy Hoops Report (report_style.py) ─────────────────────────────── */
  :root{color-scheme:light;--bg:$PAPER;--surface:#fbf8f1;--border:$HAIR;
    --text:$INK;--muted:$MUTED;--accent:$IVY;--avg:#5c564b;--ink:$INK;--warn:#8a5a00}
  body{max-width:720px;padding:20px 16px;font-size:14px}
  .table-scroll::after{background:linear-gradient(to right,rgba(246,242,232,0),var(--bg))}
  /* masthead: centred wordmark, date line, switch, then the nav between rules */
  .mast{border:0;padding:4px 0 0;margin:0;text-align:center}
  .np{display:block;width:min(100%,440px);margin:0 auto}
  .np svg{display:block;width:100%;height:auto;fill:var(--accent)}
  .mast .dl{font-size:12px;color:var(--muted);margin-top:8px;letter-spacing:.2px}
  .gsw{display:inline-flex;margin:12px auto 0;border:1px solid var(--ink);
    border-radius:999px;overflow:hidden;font-size:12.5px}
  .gsw a{padding:3px 14px;text-decoration:none;color:var(--text)}
  .gsw a.on{background:var(--ink);color:var(--bg);font-weight:600}
  .gsw a:not(.on):hover{color:var(--accent)}
  nav{justify-content:center;gap:34px;margin:12px 0 14px;
    border-top:1px solid var(--ink);border-bottom:1px solid var(--border)}
  nav a{padding:9px 2px;font-weight:500;border-bottom:0;margin:0}
  nav a.on{color:var(--accent);font-weight:700}
  /* section heads: a bold label under one thin black rule */
  h2.sec{font-size:13.5px;letter-spacing:0;text-transform:none;color:var(--text);
    font-weight:700;border-bottom:0;border-top:1px solid var(--ink);
    padding:6px 0 0;margin:26px 0 8px}
  h2.sec .aside{font-size:12px;letter-spacing:0}
  .pghd{font-family:$SERIF;font-size:21px;font-weight:700;margin:2px 0 4px}
  .jump{text-align:left;margin:0 0 10px;font-size:12.5px}
  /* What's new: no box, the label set in the serif */
  .draft{border:0;background:none;padding:0;margin-top:6px}
  .draft .lab{font-family:$SERIF;font-size:21px;font-weight:700;letter-spacing:0;
    text-transform:none;color:var(--text);margin-bottom:4px;line-height:1.2}
  .draft .lab b,.edlab b{display:block;font-family:$SANS;font-size:10.5px;
    letter-spacing:.6px;text-transform:uppercase;color:var(--warn)}
  .ed .chk{background:color-mix(in srgb,var(--warn) 12%,transparent);color:var(--warn);
    border-color:var(--warn)}
  .recap{background:none;border-left:3px solid var(--accent);padding:2px 0 2px 14px}
  /* games: a list between hairlines, not cards */
  .cards{grid-template-columns:1fr;gap:0}
  .gc{background:none;border:0;border-bottom:1px solid var(--border);padding:9px 2px}
  .gc:hover{background:var(--surface)}
  /* schedule chips echo the switch */
  .chip{background:none;border-radius:999px;color:var(--text)}
  .chip.on{background:var(--ink);border-color:var(--ink);color:var(--bg)}
  /* game program and box score: open page, rules not frames */
  .prog{background:none;border:0;padding:4px 0 0}
  .prog::before{display:none}
  .vs .crest{background:var(--surface)}
  .watch{background:none;padding:6px 0 6px 12px}
  .take{border-top:0;border-left:3px solid var(--accent);margin-top:14px;
    padding:2px 0 2px 14px}
  .take .ed{font-size:16px}
  .ldr .c,.tix a{background:var(--surface)}
  table.ls tr.ff td:first-child .mu{font-size:11px}
  table.ls td b{color:var(--accent)}
  .site-footer{text-align:center}
  .site-footer .sag{color:var(--text);font-size:12px}
"""
