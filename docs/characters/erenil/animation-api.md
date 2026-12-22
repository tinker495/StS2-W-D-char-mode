# Erenil animation dispatch

[`Erenil`](/Sts2WDCode/Characters/Erenil/Erenil.cs) passes the [combat and merchant scenes](animation-art.md#delivery-and-integration) to the BaseLib factories. [The shared mount](/Sts2WD/scenes/shared/spine_rig_mount.gd) replaces `Visuals` before conversion so `NCreatureVisuals` and `NMerchantCharacter` receive a native `SpineSprite`. [The temporary scene root](/Sts2WD/scenes/erenil/factory_root.gd) releases its direct children’s ownership before BaseLib moves them. Off-tree reparenting would otherwise retain the packed root during `AddChild`. BaseLib assigns the native owner and registers the unique names before the scene enters the tree. The attached effect nodes receive the same posed transforms.

## State ownership

`GenerateAnimator` keeps the native `CharacterModel` state graph. Its `Idle` and post-action transitions choose `low_health_loop` at or below 25% HP. Only `idle_loop` uses the separate `blink_loop` on Track 1. The other clips own their eyelids so blinks cannot open the eyes during a fall.

| Trigger | Clip | Source |
|---|---|---|
| `Attack` | `attack` | The native attack command starts the swing. `attack_hit` at 0.375 s matches `AttackAnimDelay`. |
| `Cast` | `cast` | At `cast_release` (0.417 s), the blood leaves the palm. The flight and the mist move with the skeleton root so the returning hand cannot pull them back. Native callers can wait for `CastAnimDelay`. |
| `Flood` | `flood` | The left palm scoops from the floor and pushes forward. `attack_hit` at 0.42 s. |
| `Guard` | `guard` | The [blood curtain](animation/barrier.py) reaches full height at `guard_brace` (0.155 s). Skills that grant Block and fully absorbed incoming moves can brace. |
| `Offering` | `offer` | Blood Flow and Life Transfer send a strand from the open left palm to the hovering blood. |
| `Focus` | `focus` | Other self and ally skills gather the blood close to the face. Life Drain adds it after unblocked damage, while the bolt is still dissolving. |
| `Pray` | `pray` | He bows over the upright blade and shelters the light in the other palm. Consecrated skills and prayers share it so the full solar disk stays with `consecrate`. |
| `PowerUp` | `invoke` | The default power gathers three streams from the floor into the round sphere above the palm. |
| `Consecrate` | `consecrate` | A raised palm and solar disk mark the light powers and the attacks that call down the sun. |
| `Eclipse` | `eclipse` | The lowered palm calls fangs up around the body for the shadow powers. The attacks that bring the night down add the eclipse. |
| `SolarWedge` | `exalt` | The arm rises during the power card's flight. [The blade](#solar-wedge) lights when the power takes effect. |
| `Hit` | `hurt` | Native damage owns penetrating hits, including partial blocks. |
| `Dead` | `die` | The kneeling pose holds after `DeathAnimTime`, 1.53 s. |
| `Relaxed` | `relaxed_loop` | The 5.6 s merchant loop supports the chin with a free hand. The six shop attachments keep the elbow and wrist pivots independent of combat. `eyes_shop` alternates with `eyes_closed`. |

[`ErenilCues`](/Sts2WDCode/Characters/Erenil/ErenilCues.cs) maps each card to a gesture and a tone. The hand that acts follows the card: the right one cuts and the left one works the blood. Named cards come first. Card type, `GainsBlock` and the target only decide the rest, so a new card gets a plausible gesture before anyone lists it.

[`ErenilResources.Initialize`](/Sts2WDCode/Characters/Erenil/ErenilResources.cs) subscribes the character once across players. `BeforeCardPlayed` restricts the visual cue to the acting Erenil's own skills and powers. It skips `ErenilSolarWedge` so a generic `PowerUp` cannot replace the raised arm. `BeforeAttack` runs before the command plays its swing, so it can hand the native `AttackCommand` another trigger with the matching wait. Damage still lands on the contact pose of a spell. A card that issues one command per enemy animates `Flood` and `Eclipse` only for its first command. Receiving Block outside a skill never starts it. `AfterDamageReceived` requires a living recipient, a non-self card or monster move and a positive amount of Block spent with zero damage through it. It respects `SkipHurtAnim`. These visual hooks leave wait times and damage to the game.

## Tones and spells

One body clip serves every tone. The tone chooses which effect layer answers the gesture instead of duplicating timelines.

| Tone | Left hand | Sweep | Layer |
|---|---|---|---|
| `Blood` | Sphere, bolt and curtain | The colour of the blade | [`Surf`](/Sts2WD/scenes/erenil/surf.gd) for `Flood` and for a dagger attack on all enemies |
| `Shadow` | The sphere closes into the palm. It stays only during a dagger attack. | None. The crescent replaces it. | [`Umbra`](/Sts2WD/scenes/erenil/umbra.gd) for every gesture |
| `Light` | Sphere, because his left hand always works blood | Gold with any blade | The solar disk |

Shadow never tints a blood attachment. The round silhouettes and wet highlights of the blood survive any tint, so a tinted wave reads as dark blood. `Umbra` starts at the floor and stays dry. It has no gloss and no droplets, and it fades only when an interruption dissolves the spell. Its palette matches the shadow power icons. `Eclipse` belongs to it because only shadow cards reach that gesture.

Each tone has one plain form per gesture, so a new card joins a family instead of asking for its own effect. `HasOwnShape` lists the exceptions: the breaker of Blood Wave, the lance of Shadow Spear and the eclipse of Call the Night, Lunar Eclipse and Solar Eclipse. A shape that specific reads as a mistake on any card that is not named after it. The own shape replaces or tops the plain one within the same gesture, so contact times and body clips stay shared.

Both layers extend [`apparition.gd`](/Sts2WD/scenes/erenil/apparition.gd). They bend cut-outs of one [painted page](/Sts2WD/animations/erenil/combat/erenil_spells.png) over a soft grid, because outlines drawn in code read as vector art beside the painted figure. A rising shape is cut at the ground line and never scaled up from it, so its brushwork keeps its proportions while it climbs out of the floor.

A spell takes the clip clock while its gesture owns Track 0 and then runs on by itself, so the surge and the lance finish their path when a hit, a brace or the next card takes over the body. Losing the gesture before contact dissolves the spell because its damage has no pose left to land on. Several spells can overlap, which keeps the first wave of a two-hit card alive under the second. The part behind the body draws on `Veil`, so he stands inside the breaker and between the fangs. Each scatter derives from the index of the shape, so replays and other clients draw the same picture.

## Hand poses and attacks

[Each grasp](animation/keyframes.py) selects a pair of registered drawings around the prop. The rear palm tucks under the cuff on `forearm_r`. The front fingers share `hand_r` with that palm and cover the hilt, so the prop can swivel inside a closed hand. The left hand opens from `gather_l` to `palm_l` for the curtain and the offering. The lip of `forearm_l` occupies the separate `rim_l` slot so each bare wrist can pass under the same cuff.

| Right hand | Behind the prop | In front of the prop |
|---|---|---|
| Rest, turns and solar lift, with every form | `hand_r` | `fingers_r` |
| Attack | `clench_r` | `knuckles_r` |
| Offering during the draw | `pledge_r` | `thumb_r` |

The hand changes drawing once, halfway through a turn. At that moment `turn_axis` narrows to half its width, so the basket passes edge-on between its two sides. The [silver views](animation/rig.py) reuse the same painted region. `silver_closed` and `silver_vow` register about the painted tip so the shaft sits under the thumb without moving the tip. The [solar overlay](/Sts2WD/scenes/erenil/solar_wedge.gd) reads the displayed palm to keep `turn_face` in step when Spine blends rotations across an attachment change. Both `offer` and `price` keep the basket view keyed with the fingers. Correcting the angle at `hand_r` moves the whole assembly together through the return and the next swing.

[Blood](animation/cuts.py) settles above the left palm with a small lag at the lower rim. The [upper and lower halves](animation/rig.py) compress in opposition around `meniscus` so a small change of direction preserves the round silhouette. Overlapping swings pass in front of the sphere in draw order. Two [sources](/Sts2WD/scenes/erenil/blood_magic.gd) share a gently varying 2.09 s cycle on the skeleton clock. The larger drop and the shorter one reach full stretch about half a cycle apart. The inlet and outlet follow different points on the fingers behind the posed hand, so a continuous column cannot show through the palm. Each neck thins before separation. Sampling the release position with the pose keeps a falling drop independent of hand motion and skipped draws. Continuous flow survives a new attack or a change to low health. Casting, gathering, guarding and offering transfer the liquid to their own effects.

During [Guard](animation/motion.py), `shell` carries the asymmetric `ice` mesh independently of the hand. The bent right elbow balances the outward motion of the palm. The eyes stay open through the brace and blink during recovery. The main sheet spans roughly three quarters of the figure from 0.155 to 0.36 s. Detached drops do not define its height. [Two pressure fronts](/Sts2WD/scenes/erenil/blood_magic.gd) follow the painted ridges in opposite directions in `shell` space. Broad, low-contrast currents leave the dark folds visible as the crest and then the lower edge drain into the sphere.

The native attack command can trigger `Attack` once per hit. [Playback](/Sts2WD/scenes/erenil/combat_playback.gd) bounds the shared [attack timeline](animation/cuts.py) to one 1.1 s interval before the animator queues idle. Each interval has its own `attack_hit` at the same relative time. Setting the last sampled time to the interval start keeps events from earlier swings out of the current hit.

| Form or cue | First swing | Next swing |
|---|---|---|
| Silver or gold | `RISE` | `PLUNGE` |
| Light | `SUNDOWN` | `DAYBREAK` |
| HP paid before attacking | `PRICE` | `PLUNGE` with either dagger, `SUNDOWN` with light |

The sprite owns the alternation. During a combination the next attack blends from the previous swing for 0.207 s of clip time. The fist stays closed through the handoff. Both strokes share the same hovering blood. The blend ends before the new sweep starts. `BeforeAttack` marks Ritual Dagger, Blood Wave, Hemorrhage and Burning Blood once per command because each pays HP before its first strike. The first trigger consumes the mark. A later hit in the same command has no second offering. The [sweep](/Sts2WD/scenes/erenil/sweep.gd) follows the same arc for both daggers. The visible blade selects its gradient and the tint of `edge`. The four points of `glint` store brightness in alpha. White RGB lets `edge`, `sun_cross`, `sun_ray` and `sun_glint` supply their own colours. The glint shifts from silver white to gold to pale platinum while the timeline retains control of opacity. A single strip shares the highlight and translucent edges. Arc length controls the taper. The full wash reaches 93% of the path before all bands narrow together at the live tip.

[Offering](animation/invocations.py) draws the blade across the open left palm from 0.301 to 0.424 s. [Price](animation/cuts.py) compresses this stroke to 0.155–0.246 s so the withdrawing arm can continue into the attack at 0.375 s. The [mark](/Sts2WD/scenes/erenil/blood_magic.gd) follows `hand_l` from (68, 41) to (31, 21) for the daggers. With `sunlight` it runs from (62, 13) to (32, 1) on the exposed part of the palm. The thread starts on that same curve and reaches `orb` before the returning light can obscure its source. A gold-to-platinum gradient follows `sun_axis` at the join between `lit` and `sunlight` and leaves the blade length unchanged. [The drawing routines](/Sts2WD/scenes/erenil/ritual_strokes.gd) share the combat scene's gradients across the foreground and the layer behind the figure.

## Victory sequence

In v0.115.0, `TheArchitect.AnimPlayerAttackIfNecessary` shuffles the list from `GetArchitectAttackVfx` and splits the score across its entries. Erenil supplies three slash or stab effects and two blood impacts in a fresh list, preserving all five hits. The game requests `Attack` with a fixed 0.1 s wait in this room. A regular windup would restart before contact. `ActionTiming` reads the owner's `CurrentRoom.IsVictoryRoom` to reach the same 0.375 s pose in 0.1 s, or in 0.05 s in Fast.

The [playback layer](/Sts2WD/scenes/erenil/combat_playback.gd) ends the mix before the sweep and samples one complete contact before recovery. Fast retains the native pause between strikes, so recovery caps at four times clip speed. In Instant the game issues all five cues in the same frame and the last pose remains visible.

## Solar Wedge

Each combat sprite owns its previous state because two players can share the same character model. `BindSolarWedge` reads the owner's state on mount and listens to `CombatManager.Instance.StateTracker.CombatStateChanged` until the sprite leaves the tree. The native tracker coalesces removals and insertions during a pile transfer. `PlayPile` cues the arm in advance so the animation never delays play.

| Owner state in priority order | [Right hand](base-art.md#delivery-and-integration) | `solar_wedge` time |
|---|---|---|
| The creature has `ErenilSolarWedgePower`, even after the last card leaves combat | `lit` and `sunlight` | Clip end at 1.06 s |
| `PlayerCombatState.AllCards` contains an `ErenilSolarWedge`, including generated copies in any of the five combat piles | `auric` | 0.45 s |
| Neither condition holds, including a card present only in the run deck | `silver` | 0 s |

[The overlay](/Sts2WD/scenes/erenil/solar_wedge.gd) follows the skeleton clock so a hit can interrupt the body without interrupting the change. It reverses from its current pose if the last copy or power disappears. Mounting with a copy starts at the 0.15 s grip change so the first frame already shows gold. The raising pose can hold while the card is in flight. Only the applied power lets the light grow. The red eyes, cheeks and framing locks share `face`. The merchant and powered colours cover just the two eyes so neither changes the hairline. The `iris` slot fades in `eyes_gold` from 0.498 to 0.638 s alongside `sunlight` and fades out on reversal. `eyes_closed` draws above both, so blinking cannot change the active colour.

The [three resting poses](animation/stances.py) share the same 4.6 s body cycle and differ only at the wrist. The overlay samples `watch_loop` and `dawn_loop` at the current `idle_loop` animation time, preserving its random offset and leaving the native action and low health poses alone. `exalt` settles into this lowered stance. For an offering, the grip turns a few degrees to register the straight edge against the same open palm as the curved blade. The [light axis](animation/rig.py) changes length only during activation or reversal. [Wrist and elbow timing](animation/keyframes.py) keeps the fully extended blade above the boots on recovery.

## Timing and facing

The game starts each loop at a random point of its breath. The default 0.08 s mix dropped the body into it after every card, so playback settles into any `_loop` over 0.3 s. Actions keep the short mix to answer the card at once.

[Playback](/Sts2WD/scenes/erenil/combat_playback.gd) samples the current game speed at the start of each action. Fast halves short native waits. The clip and its entry blend both run at double speed so the extended blade clears the ground on the way to the palm. Instant skips the wait. Holding the attack, guard or cast cue until the first resolved pose keeps it visible even at a low refresh rate. Playback then resumes at double speed. Damage stays under native control.

[Consecutive strokes](/Sts2WD/scenes/erenil/combat_playback.gd) keep the fingers closed through the handoff. On the return stroke the wrist leads until the elbow rises. An unrelated action can interrupt this motion at any point. Blending two high poses in local joint angles can put the extended blade underfoot, so the [light form](/Sts2WD/scenes/erenil/solar_wedge.gd) folds the elbow during the blend. The counter-rotation preserves the blade angle and length. The hand follows the actual angle of the grip until the new attachment takes over.

A hit, a brace or a fresh cast can replace Track 0 after release. The [flight keys](animation/motion.py) also form `blood_flight`, a pose limited to the airborne drops and mist. Playback applies these keys directly before world transforms until the mist clears or the next release takes over. This keeps the game’s `CreatureAnimator` from processing a second completion. Reading track time on both sides of the native update excludes random idle offsets and preserves the speed of the original release.

`_sample_cut` records the root-local transforms of `carry` on an isolated instance of the same skeleton once, at 240 samples per second. This retains the sweep when Instant skips the windup. Each player projects the last 105 ms with the current blade length, wrist rotation and facing. The live grip supplies the endpoint for the [tapered sweep](/Sts2WD/scenes/erenil/sweep.gd). A turn or seek can never join points from opposite facings. A new Track 0 animation clears the stroke.

## Local verification

A clean [raw seam matrix](/docs/agents/cutout-motion-review.md#full-seam-gate) covers the exported clips. It cannot see the final transforms applied by the game. [The atlas and track check](/scripts/check_erenil_art.py) inspects the shipped regions, figure proportions, resting poses, sphere offsets and separate grips. A single connected mask keeps the finger pads attached, even inside a closed grip’s outline. Both merchant bracers need continuous contours. Dark cuff patches, metallic residue, broad feathering and long straight edges are reasons to inspect the actual drawing. [The installed probe](/scripts/erenil/check-installed.ps1) samples [native poses](/scripts/erenil/check.gd) using the installed PCK to catch changes that occur after Spine has blended tracks. Run it through `dev.ps1 observe -ScriptPath scripts/erenil/check-installed.ps1` after deployment. Inspect the complete guarded figure and the contact frames in both facings, including the gaps between the samples in the static contact sheet.
