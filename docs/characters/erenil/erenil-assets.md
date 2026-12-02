# Erenil Asset Status

This index records the current tracked runtime assets and model bindings for **Erenil** (`STS2WD-ERENIL`). See [art direction](erenil-art.md) for visual approval status, [Erenil's design](erenil.md) for identifiers and save compatibility, and [deployment status](/docs/deployment-status.md) for recorded local installations.

## Model and Scene Status

- The [standing master](base-art.md#delivery-and-integration) is available as a source for future in-game art.
- [Erenil.cs](/Sts2WDCode/Characters/Erenil/Erenil.cs) subclasses `PlaceholderCharacterModel` and binds `CustomRestSiteAnimPath` to the [seated scene](/Sts2WD/scenes/erenil/rest_site.tscn). Its [seated painting](/Sts2WD/animations/erenil/rest/rest_master.png) shares a canvas with the cast-shadow and fire-rim masks under Act lighting and synchronized campfire flicker ([seated_illustration.gd](/Sts2WD/scenes/rest_site/seated_illustration.gd)). The other scenes and outline use the template bindings.
- `ErenilCardPool` contains 85 character-owned cards and uses the black-red frame with gold and white corner ornaments described in [card frames](cards-frames.md). The relic pool contains five models; card portraits and relic/power icons still use native placeholder art. No exclusive potions are registered.

## Placeholder UI Textures

All six tracked UI textures under `Sts2WD/images/charui/erenil/` are template placeholders using Tier 3 lossless WebP `.import` settings (`max(w, h) <= 256`).

| File | Dimensions | Runtime binding |
|---|---|---|
| [character_icon.png](/Sts2WD/images/charui/erenil/character_icon.png) | `128 × 128` | `Erenil.CustomIconTexturePath` |
| [char_select.png](/Sts2WD/images/charui/erenil/char_select.png) | `132 × 195` | `Erenil.CustomCharacterSelectIconPath` |
| [char_select_locked.png](/Sts2WD/images/charui/erenil/char_select_locked.png) | `132 × 195` | `Erenil.CustomCharacterSelectLockedIconPath` |
| [map_marker.png](/Sts2WD/images/charui/erenil/map_marker.png) | `128 × 128` | `Erenil.CustomMapMarkerPath` |
| [big_energy.png](/Sts2WD/images/charui/erenil/big_energy.png) | `74 × 74` | `ErenilCardPool`, `ErenilRelicPool`, `ErenilPotionPool` `BigEnergyIconPath` |
| [text_energy.png](/Sts2WD/images/charui/erenil/text_energy.png) | `24 × 24` | `ErenilCardPool`, `ErenilRelicPool`, `ErenilPotionPool` `TextEnergyIconPath` |

## Mana Indicator

`ErenilManaBorder` in [the HUD implementation](/Sts2WDCode/Characters/Erenil/ErenilManaBorder.cs) draws the purple energy-counter outline at runtime. It uses the native energy orb's bounds and does not require a raster texture or replace the counter scene. The 8-unit stroke remains bright at zero energy and is visible only with positive Mana. [Integration details](cards-api.md#mana-hud) describe event ownership and layout. Installation status is owned by the shared [deployment record](/docs/deployment-status.md).

마력의 버프 아이콘은 숨기고, 에너지 표시의 원작 툴팁에 마력 설명을 함께 표시합니다. 마력 카드 키워드와 에너지 표시가 같은 짧은 설명을 사용합니다.

## Text and Localization Resources

- Character text preset: [erenil.json](/Sts2WD/character_text/erenil.json) (`characterId`: `STS2WD-ERENIL`)
- Base localization tables: [kor/characters.json](/Sts2WD/localization/kor/characters.json), [eng/characters.json](/Sts2WD/localization/eng/characters.json), [kor/ancients.json](/Sts2WD/localization/kor/ancients.json), [eng/ancients.json](/Sts2WD/localization/eng/ancients.json)

## Pending Assets

Custom standing and selection scenes, character icon outline, card portraits, and relic/power icons are not yet created.
