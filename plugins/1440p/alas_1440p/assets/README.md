# Real 1440P template variants

CN / MuMu12 / 2560×1440 / 360 DPI, captured 2026-10-23. Cropped after the
same INTER_AREA normalization used by the plugin. These are UI text regions;
no player identifiers or resource counters are included.

- `cn/NAV_GENERAL.png`: normalized area `(52,436,127,457)`, selected general shop.
- `cn/CLEAR_MODE_TITLE.png`: normalized area `(960,586,1036,606)`, clear-mode title.
- `cn/ZONE_DANGEROUS.png`: normalized area `(87,310,171,322)`, ordinary OS zone
  title captured 2026-10-28 on the same CN/MuMu12/1440P setup. Used only after
  all upstream zone templates fail and the globe overview marker matches.
- `cn/GUILD_DISPATCH_FLEET_UNFILLED.png`: `(982,645,1122,670)`, disabled guild
  dispatch label captured 2026-11-02. Its fallback also requires recommendation
  context and rejects the upstream active-blue color state.
- `cn/ZONE_OBSCURE.png`: `(85,302,172,322)`, CN native-1440P obscure zone title,
  captured 2026-11-03. Shares the globe-context and upstream-first zone fallback.
- `cn/ZONE_SAFE.png`: `(85,301,172,322)`, CN native-1440P safe zone title,
  captured 2026-11-07, with the same globe-context and upstream-first fallback.
- `cn/ZONE_ABYSSAL.png`: `(85,302,171,322)`, CN native-1440P abyssal zone title,
  captured 2026-12-03, with the same globe-context and upstream-first fallback.

Only these exact button names, areas, server and native size may use the
fallback. Existing upstream templates remain the first choice.

Derived from Azur Lane game UI. Distributed with the project's existing game
asset compatibility material; no claim of ownership over game artwork.
