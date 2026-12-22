# 에레닐의 파워

혈기는 심장, 핏빛 저주는 가시에 찔린 핏방울, 피의 원천은 넘치는 잔으로 그렸다. 같은 붉은색이 나란히 놓여도 바깥 모양이 다르다. 보라색 마력석은 원소 흡수의 소용돌이와 마력의 샘에서도 보인다.

주문 복제는 붉은 핏방울 한 쌍으로 표시한다. 다음 카드에만 적용되는 효과에는 금색 테두리와 흰 별이 붙는다. 사역마는 에레닐이 소매 속에서 꺼내 보내는 박쥐다. 날개 아래의 청록색 화살표는 카드가 손으로 돌아오는 효과를 나타낸다.

기원 횟수는 모은 두 손, 축성 횟수는 펼친 책으로 구분한다. 횟수가 오른쪽 아래를 가려도 상징이 보이도록 주요 형태를 가운데에 모았다.

[태양의 쐐기](/Sts2WD/images/powers/big/erenil_solar_wedge_power.png)는 왼쪽 아래의 둥근 금색 자루 끝부터 오른쪽 위로 길게 뻗은 백금빛 검날까지 한눈에 들어온다. 작은 [상태 표시줄 아이콘](/Sts2WD/images/powers/erenil_solar_wedge_power.png)에서도 날과 직각으로 뻗은 황금 손보호대가 또렷하다.

## Delivery and Integration

[`ErenilPower`](/Sts2WDCode/Characters/Erenil/Powers/ErenilPower.cs) inherits the model-entry lookup in [`Sts2WDPower`](/Sts2WDCode/Powers/Sts2WDPower.cs). Each linked master is fitted proportionally to about 87.5% of a 256 × 256 transparent square. The corresponding 64 × 64 icon uses the same basename under `Sts2WD/images/powers/`. The [localized titles](/Sts2WD/localization/kor/powers.json) for `spell_duplication` and `next_double` coincide, so a gold outline and a four-point glint distinguish the primed effect at HUD scale.

| Family | Master by model stem |
|---|---|
| Blood | [blood](/Sts2WD/images/powers/big/erenil_blood_power.png), [blood_curse](/Sts2WD/images/powers/big/erenil_blood_curse_power.png), [blood_source](/Sts2WD/images/powers/big/erenil_blood_source_power.png) |
| Curses and shadows | [aggravation](/Sts2WD/images/powers/big/erenil_aggravation_power.png), [cursed_hound](/Sts2WD/images/powers/big/erenil_cursed_hound_power.png), [shadow_rift](/Sts2WD/images/powers/big/erenil_shadow_rift_power.png), [shadow_theater](/Sts2WD/images/powers/big/erenil_shadow_theater_power.png), [familiar](/Sts2WD/images/powers/big/erenil_familiar_power.png) |
| Mana | [mana](/Sts2WD/images/powers/big/erenil_mana_power.png), [mana_next_turn](/Sts2WD/images/powers/big/erenil_mana_next_turn_power.png), [mana_spring](/Sts2WD/images/powers/big/erenil_mana_spring_power.png), [grave](/Sts2WD/images/powers/big/erenil_grave_power.png) |
| Spells | [spell_haste](/Sts2WD/images/powers/big/erenil_spell_haste_power.png), [spell_amplification](/Sts2WD/images/powers/big/erenil_spell_amplification_power.png), [spell_duplication](/Sts2WD/images/powers/big/erenil_spell_duplication_power.png), [next_double](/Sts2WD/images/powers/big/erenil_next_double_power.png), [spell_block](/Sts2WD/images/powers/big/erenil_spell_block_power.png) |
| Prayer and consecration | [prayer_count](/Sts2WD/images/powers/big/erenil_prayer_count_power.png), [consecration](/Sts2WD/images/powers/big/erenil_consecration_power.png), [asceticism](/Sts2WD/images/powers/big/erenil_asceticism_power.png), [blessing](/Sts2WD/images/powers/big/erenil_blessing_power.png), [crown_of_radiance](/Sts2WD/images/powers/big/erenil_crown_of_radiance_power.png) |
| Light and stars | [full_light](/Sts2WD/images/powers/big/erenil_full_light_power.png), [holy_spirit](/Sts2WD/images/powers/big/erenil_holy_spirit_power.png), [holy_star](/Sts2WD/images/powers/big/erenil_holy_star_power.png), [lord_of_the_sky](/Sts2WD/images/powers/big/erenil_lord_of_the_sky_power.png) |
| Sun and zodiac | [solar_fire](/Sts2WD/images/powers/big/erenil_solar_fire_power.png), [solar_wedge](/Sts2WD/images/powers/big/erenil_solar_wedge_power.png), [trial_of_the_sun](/Sts2WD/images/powers/big/erenil_trial_of_the_sun_power.png), [zodiac](/Sts2WD/images/powers/big/erenil_zodiac_power.png) |

[`ErenilManaPower`](/Sts2WDCode/Characters/Erenil/Powers/ErenilManaPower.cs) exposes both icon sizes but opts out of the visible power strip. The [counter and tooltip](ui-art.md#mana-indicator) carry that state.
