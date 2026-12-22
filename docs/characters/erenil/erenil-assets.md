# Erenil asset bindings

[`Erenil`](/Sts2WDCode/Characters/Erenil/Erenil.cs) registers the scenes and textures for `STS2WD-ERENIL`. The [standing master](base-art.md#delivery-and-integration) anchors the identity across the following owners.

| Owner | Resource mapping |
|---|---|
| Combat, merchant, rest site | [Scenes, atlases and motion sources](animation-art.md#delivery-and-integration) · [Animation dispatch](animation-api.md) |
| Solar Wedge | [Right-hand variations](base-art.md#delivery-and-integration) · [Combat copy and power binding](animation-api.md#solar-wedge) |
| Character selection | [Buttons, illustration, overlay and transition](selection-art.md#delivery-and-integration) |
| Portrait, map, multiplayer, counters and card movement | [UI textures, dimensions and native layers](ui-art.md#delivery-and-integration) |
| Five relics and the owner's `YummyCookie` | [Relic textures and outlines](relics-art.md#delivery-and-integration) |
| Thirty powers | [Power icon pairs and Mana visibility](powers-art.md#delivery-and-integration) |
| Card frames | [Frame resources](cards-frames.md) · [Card integration](cards-api.md) |

The [card base](/Sts2WDCode/Characters/Erenil/Cards/ErenilCard.cs) retains type-based native fallback portraits. Sound bindings remain inherited. There are no Erenil-exclusive potion models.

## Text and Localization Resources

[Character text](/Sts2WD/character_text/erenil.json) uses the same character ID as the [Korean](/Sts2WD/localization/kor/characters.json) and [English](/Sts2WD/localization/eng/characters.json) names and the [Korean](/Sts2WD/localization/kor/ancients.json) and [English](/Sts2WD/localization/eng/ancients.json) Ancient lines. See [character design](erenil.md) for save identity and the [shared deployment record](/docs/deployment-status.md) for installation scope.
