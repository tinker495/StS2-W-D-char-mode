# 에레닐의 초상과 전투 표시

상단 초상에는 은빛 목걸이와 벽돌빛 어깨까지 담았다. 지도에서는 어깨를 덜어내 검은 눈과 굵은 머리카락이 작은 길목에서도 보인다. 초상과 지도 표식, 손짓에는 [전신 원화](base-art.md#외형)와 같은 상아빛 피부와 장밋빛 그늘을 썼다. 멀티플레이 손짓은 손가락이 바뀌어도 손목 아래의 갈색 토시와 붉은 소매가 같은 자리에 남는다.

에너지 구슬의 은테를 따라 피가 고이고 양쪽에서 한 방울씩 맺힌다. 안쪽을 짙은 자줏빛으로 비워 가운데 숫자가 또렷하다. 에너지를 얻으면 주변의 핏방울이 구슬로 빨려 들어가고 붉은 물결이 은테 안으로 잦아든다. 마력이 있으면 보라색 테두리가 켜진다. 에너지를 다 써서 안쪽이 어두워져도 마력이 남아 있는지 구별할 수 있다.

파워 카드가 에레닐에게 날아올 때 남기는 붉은 줄기에서 핏방울이 떨어진다. 카드가 닿으면 줄기는 가늘어지고 끝에 맺힌 한 방울도 사라진다.

## Delivery and Integration

| Binding on [`Erenil`](/Sts2WDCode/Characters/Erenil/Erenil.cs) | Resource and registration |
|---|---|
| `CustomIconPath`, `CustomIconTexturePath` | [Portrait scene](/Sts2WD/scenes/erenil/portrait.tscn) and direct texture consumers share the [128 × 128 bust](/Sts2WD/images/charui/erenil/character_icon.png). The alpha bounds leave room for the outline. |
| `CustomIconOutlineTexturePath` | [128 × 128 white mask](/Sts2WD/images/charui/erenil/character_icon_outline.png) expanded from the bust alpha by 2 px |
| `CustomMapMarkerPath` | [128 × 128 head](/Sts2WD/images/charui/erenil/map_marker.png) fitted independently to keep the chin and hair tips |
| `CustomArm*TexturePath` | [Point](/Sts2WD/images/charui/erenil/hands/point.png), [rock](/Sts2WD/images/charui/erenil/hands/rock.png), [paper](/Sts2WD/images/charui/erenil/hands/paper.png) and [scissors](/Sts2WD/images/charui/erenil/hands/scissors.png) use 422 × 1200 canvases. The pointing fingertip covers (163, 10). All four share the pixels from row 385 down, including the sleeve fade. |

The [card](/Sts2WDCode/Characters/Erenil/ErenilCardPool.cs), [relic](/Sts2WDCode/Characters/Erenil/ErenilRelicPool.cs) and [potion](/Sts2WDCode/Characters/Erenil/ErenilPotionPool.cs) pools use [24 px inline](/Sts2WD/images/charui/erenil/text_energy.png) and [74 px large](/Sts2WD/images/charui/erenil/big_energy.png) exports from one orb design. `CustomEnergyCounterPath` loads [the counter scene](/Sts2WD/scenes/erenil/energy_counter.tscn) with the [256 px combat orb](/Sts2WD/images/charui/erenil/combat_energy.png) at `Layers/Layer1`. BaseLib converts the scene to `NEnergyCounter` and supplies its native number and particle containers. The native energy gain signal restarts [a 0.56 s blood ripple](/Sts2WD/materials/erenil/refill.gdshader) behind the orb. The shader reads particle age so repeated gains restart the drops together.

## Card Movement

`CustomTrailPath` selects [the blood trail](/Sts2WD/scenes/erenil/blood_trail.tscn) wherever the game requests Erenil's character trail. [Registration](/Sts2WDCode/MainFile.cs) uses a dedicated [`ErenilBloodTrail` factory](/Sts2WDCode/Characters/Erenil/ErenilBloodTrail.cs) so other characters keep their own conversions. The native `NCardTrailVfx` owns the follow target, fade and disposal. Its `Sprites` child rotates with the card, so the [stream and droplets](/Sts2WD/scenes/erenil/blood_trail.gd) retain their positions in canvas space. The effect uses distance travelled for droplet spacing and leaves the game RNG untouched.

## Mana Indicator

[`ErenilManaBorder`](/Sts2WDCode/Characters/Erenil/ErenilManaBorder.cs) draws outside `Layers` to keep the native depletion shader from darkening the Mana cue. Only positive Mana draws the 8-unit violet outline. Other characters can receive the outline without changing their energy art. See [Mana HUD](cards-api.md#mana-hud) for tooltip ownership.
