# Mercurius Art Direction

## 카드 테두리

어두운 청회색 본체와 가는 금색 외곽선, 금색 안쪽 테두리은 [카드 테두리](cards-frames.md)에 정의합니다. 제목 띠와 일러스트 테두리는 기존 희귀도 표시를 유지합니다.

## UI and Standing Art

[UI and standing art](ui-art.md) and the [selection illustration](selection-art.md) own the low-angle selection tile, relaxed gaze, UI compositions, and reference roles. [base.png](base.png) defines character identity across these assets.

## Branch A standing master

[Base art specification](base-art.md) defines the approved [base.png](base.png) palette, framing, and references. [Base assets](base-assets.md) maps the painting to the shared standing sprite.

## Basic Strike Portrait

The applied portrait shows a compact medieval crossbow in three-quarter close-up, with a bolt leaving the rail toward the upper right. The wood stock, transverse steel bow limbs, connected string, and brass fittings read against a red and burgundy background. Native `StrikeIronclad` and `StrikeSilent` portraits guided composition and rendering. Use the [applied portrait](mercurius-assets.md#cards-and-power-icons) for the current card artwork.

## Relic production brief

Five separate relic icons are specified below as isolated object references, not a character appearance base. Use the original-game relic/potion sheet for compact silhouettes, broad values and small-scale readability only. Generate every object separately on true transparent alpha, without scenery, floors, shadows, UI or text; preserve the complete painting in size conversion. A few broad material planes should remain readable at 94 and 48 px.

| Korean title | Filename slug (production mapping, not a model ID) | User-confirmed visual source and production direction |
|---|---|---|
| 용의 이정표 | mercurius_dragons_waymark | Starter relic: one continuous tarnished silver hoop with restrained antique wear and a broad, faceted sapphire set low inside the widened top band with a thin rim; keep gemstone and hoop distinct at small icon sizes |
| 샛별 | mercurius_morning_star | Hanging dark-metal lantern with tree, support, and scenery removed, translating the amber light into a small warm star-like core |
| 불꽃 두루마리 | mercurius_flame_scroll | Unfurling parchment scroll with a restrained orange/gold flame accent matching the flame title rather than a green aura |
| 방호의 결속 | mercurius_bond_of_protection | Elongated green crystal pendant with a dark silver dragon-like cap, simplifying wrapping and short chain connection into broad protective metal shapes |
| 세계의 기억 | mercurius_memory_of_the_world | Round gold disc with a luminous three-armed spiral, retaining the large triskelion and simplifying the knotwork rim |
