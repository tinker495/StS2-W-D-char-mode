# 에레닐의 유물

불사의 피에는 핏방울을 감싸는 은빛 무한대 고리가 있다. 선혈의 낙인은 핏방울을 가로지르는 고리가 금빛이고, 표면에는 흰 별 모양의 빛이 비친다. 쿠키는 이 모양을 딸기잼과 흰 설탕 장식으로 옮겼다.

사르카발은 ‘은의 송곳니’라는 이름을 지닌 짧은 은빛 검이다. [전신 원화](base-art.md#외형)에서처럼 날이 휘고 손잡이 바깥을 은색 고리가 감싼다. 초승달 장식이 검에 깃든 달의 마법을 나타낸다. 개요는 별이 찍힌 붉은 봉인으로 묶은 두루마리다. 천변만화의 파이프는 구부러진 나무 대통 위로 청록색과 연보라색 연기가 엇갈려 피어오른다.

## Delivery and Integration

[`ErenilRelic`](/Sts2WDCode/Characters/Erenil/Relics/ErenilRelic.cs) inherits [`Sts2WDRelic`](/Sts2WDCode/Relics/Sts2WDRelic.cs) lookup by model entry. In `Sts2WD/images/relics/` each `erenil_<stem>.png` has a 94 px icon, a white `erenil_<stem>_outline.png` derived from its alpha at radius 2, and a 256 px `big/` master. Fitting the longer visible side to about 82% of the square leaves space for the outline at belt size.

| Owner | Stem |
|---|---|
| `ErenilImmortalBlood` | [immortal_blood](/Sts2WD/images/relics/big/erenil_immortal_blood.png) |
| `ErenilSanguineBrand` | [sanguine_brand](/Sts2WD/images/relics/big/erenil_sanguine_brand.png) |
| `ErenilSarcabal` | [sarcabal](/Sts2WD/images/relics/big/erenil_sarcabal.png) |
| `ErenilOutline` | [outline](/Sts2WD/images/relics/big/erenil_outline.png) |
| `ErenilProteanPipe` | [protean_pipe](/Sts2WD/images/relics/big/erenil_protean_pipe.png) |
| [`Erenil.CustomYummyCookie`](/Sts2WDCode/Characters/Erenil/Erenil.cs) | [yummy_cookie](/Sts2WD/images/relics/big/erenil_yummy_cookie.png) |

The last row supplies all three paths through `RelicIconData` for the native cookie when owned by Erenil. It adds no entry to [the relic pool](/Sts2WDCode/Characters/Erenil/ErenilRelicPool.cs).
