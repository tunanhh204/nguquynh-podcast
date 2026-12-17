# Audit v2.3.21 → v2.4.0 (side panel)

## Files
| File | Owns | v2.4.0 |
|---|---|---|
| sidepanel.html | Markup of the side panel | Restructured (header, actions block, settings groups). Edited |
| sidepanel.css | All styling | New tokens + v2.4.0 layout block. Edited |
| sidepanel.js | UI ↔ content-script bridge, render, bindings | Only added: title controls, `title` passed on load, version label |
| content.js | Automation on docs.google.com/videos | Added `setVidsTitle`, `title` command, `projTitle`/`autoTitle` defaults, auto-title in `load` |
| theme.js | Light/dark switch (localStorage `ps_ui_theme`) | Untouched (`#themeBtn` moved into header, same id) |
| background.js, inject.js, policy.js, validate.js, qc.js, vault.js, viewer.* | Downloads, page hooks, rules, vault | Untouched |

## Frozen contract (must not change)
- 83 element IDs of v2.3.21 `sidepanel.html` (list harvested before editing).
- Selectors used by JS: `.top`, `.pr-head .mut` (its last child text node), `.tab[data-t]`, `.pane` + `pane-run|set|log`, classes `on`, `over`, `scrolled`; generated classes `row`, `cur`, `fchip`, `vcard`, `shotsel`, `data-f/-del/-full/-pick/-vers`.
- Commands to content.js: ping, load, fixjson, ackreview, redo, pick, finalize, image, shot, cfg, select, start, retry, stop, newsession, resetall, skip, regen, audit, one, grab, check, qcnow, diag, diagdur, selftest, clearlog. Added: `title`.
- Storage keys: `ps_live`, `ps_img`, `ps_imgs`, `ps_folder`, `ps_episode`; localStorage `ps_ui_theme`, `ps_flt`.
- New cfg keys (in `ps_live.cfg`): `projTitle`, `autoTitle` (default true).

## New UI elements
`appVer`, `pTitle`, `tProjTitle`, `cAutoTitle`, `bTitle`.
