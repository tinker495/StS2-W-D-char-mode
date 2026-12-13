# Realta animation dispatch and scene factories

This contract uses BaseLib 3.4.8 and the native `libspine_godot` `SpineSprite` runtime adopted in [ADR-0008](/docs/adr/0008-native-spine-rigs-and-artifact-refresh.md). `Realta.CustomVisualPath`, `CustomMerchantAnimPath`, `CustomRestSiteAnimPath`, and `CustomCharacterSelectBg` return the game scenes listed in the [resource mapping](animation-assets.md#current-scene-and-property-connections). Compiled `rig-c` (Spine 4.3) packages are downgraded by [export_spine42.py](/scripts/export_spine42.py) to Spine 4.2 `.spjson`, `.spatlas`, and 4px-aligned `.png` atlases and mounted at runtime by [spine_rig_mount.gd](/Sts2WD/scenes/shared/spine_rig_mount.gd) before parent `_Ready()` callbacks inspect the node tree.

## Combat and merchant

`CustomCharacterModel.RegisterSceneConversions()` registers the preload paths. [spine_rig_mount.gd](/Sts2WD/scenes/shared/spine_rig_mount.gd) replaces the `Node2D` placeholder on `NOTIFICATION_SCENE_INSTANTIATED` because BaseLib converts the scene before the parent enters the tree. This preserves the child effects and makes the native player available during conversion.

- **Combat ([combat.tscn](/Sts2WD/scenes/realta/combat.tscn), `mount_mode = "replace_self"`):** `NCreatureVisualsFactory` converts the root to `NCreatureVisuals` while retaining `%Visuals`, `Bounds`, `IntentPos`, and unique `CenterPos`, `OrbPos`, `TalkPos`, and `FormVfx`. `%Visuals` becomes a `SpineSprite` (`HasSpineAnimation == true`), so `NCreature` calls `Realta.GenerateAnimator(MegaSprite, Creature)` directly.
- **Merchant ([merchant.tscn](/Sts2WD/scenes/realta/merchant.tscn), `mount_mode = "replace_self"` + [SpineMerchantScenePatch.cs](/Sts2WDCode/Characters/SpineMerchantScenePatch.cs))**. BaseLib 3.4.8 stores conversion callbacks with `as Action<Node>`. The patch registers an `Action<Node>` for the `NMerchantCharacter` conversion so it can promote the mounted `SpineSprite` to the first child before `_Ready()` binds the player. The merchant starts `relaxed_loop` at a random time. One zero-time update after this seek gives even a late arrival its seated pose on the first draw. Standalone renders keep `%Visuals` under the wrapper, as do ordinary `Sprite2D` merchants.

`Realta.GenerateAnimator` registers these state transitions (omitting vanilla's unused `low_health_loop` so `CreatureAnimator` never warns on missing clips):

| Trigger | Spine Track 0 clip | Loop / next state | Notes |
|---|---|---|---|
| `Idle` | `idle_loop` | Looping | Track 1 simultaneously loops `blink_loop` (`3.60 s`) in combat and clears Track 1 whenever Track 0 switches to another clip. |
| `Relaxed` | `relaxed_loop` | Looping | Default merchant crouch loop (`8.00 s`). |
| `Attack` | `attack` | Returns to `idle_loop` | Selects a melee strike, a throw, or an enchanted cut. Every `1.05 s` take emits `attack_hit` once at local `0.54 s` (`Realta.AttackAnimDelay`). |
| `Guard` | `guard` | Returns to `idle_loop` | Both hands brace the diagonal shaft. At `guard_brace` (`0.18 s`), `sigil_inner` shows the physical contact stroke `staff_impact` between them. Combat playback runs at least `1.5×` so the brace lands within `0.12 s` of the confirmed block. |
| `Hit` | `hurt` | Returns to `idle_loop` | Recoil with hurt expression (`0.80 s`). |
| `SpellCast` | `cast` | Returns to `idle_loop` | An active skill spell releases the left-hand sigil at local `0.25 s` (`cast_release`). |
| `Dead` | `die` | Non-looping hold (`2.20 s`) | Releases weapon at `0.12 s` (`weapon_release`); core body settles on the floor by `1.66 s` (`Realta.DeathAnimTime`). |

[Realta.AfterDamageReceived](/Sts2WDCode/Characters/Realta/Realta.cs) uses the resolved damage of the receiving player. An incoming move must spend positive Block and leave no damage through it to trigger `Guard`. This includes spending exactly the last point of Block. A zero-damage move can report `WasFullyBlocked` without spending any Block. Native `CreatureCmd.Damage` owns `Hit` on penetration, including partial blocks. Self damage and `SkipHurtAnim` retain native suppression. [CardPlayAnimationPatch](/Sts2WDCode/Cards/CardPlayAnimationPatch.cs) handles only explicit [card overrides](/Sts2WDCode/Cards/Sts2WDCard.cs), so gaining Block cannot interrupt an attack or cast.

[RealtaSpellCard](/Sts2WDCode/Characters/Realta/Cards/RealtaSpellCard.cs) captures the last-energy condition before refunds. Skill effects call `PlaySpellCast` from the active effect branch. [Aura of Vigor](/Sts2WDCode/Characters/Realta/Cards/RealtaAuraOfVigor.cs) also needs Weak to remove. The dedicated `SpellCast` trigger keeps borrowed cards sending `Cast` or `PowerUp` from showing the spell sigil.

### Selecting an attack

[Realta.GenerateAnimator](/Sts2WDCode/Characters/Realta/Realta.cs) enables [AttackMotion](/Sts2WD/scenes/realta/attack_motion.gd) on its own sprite. Two independent draws cover the three melee takes and three throws. Each set plays once in shuffled order before refilling, with no immediate repeat across the refill. A local generator per set keeps the choices independent of gameplay randomness and other actors sharing the skeleton. Unaimed standalone playback defaults to the thrust.

`RealtaSpellCard.CreateSpellAttack` binds the animation to the damage command when the spell is active. Its attacker FX callback arms `spell` for the next synchronous Track 0 start on that sprite. The hit comes from the same attack command, once per swing even with multiple targets. Each target receives the slash effect. The left hand charges the blade and then closes on the shaft within `spell`, so the transfer needs no second trigger or `cast_release` event. This take leaves both shuffle orders and the throw projection untouched.

Only [RealtaGlaiveCard](/Sts2WDCode/Characters/Realta/Cards/RealtaGlaiveCard.cs) arms a throw for Realta. Both Flying Glaive and Iordina Mac Bethlehem use the attack command's attacker FX callback, after target validation and immediately before the native trigger. The target's `VfxSpawnPosition` belongs to that Track 0 start in that frame. Reclaim can fetch either card without arming a throw. Playing a retrieved attack follows the same route as playing it from the deck.

The game queues the return to idle immediately after starting `attack`. The native `animation_started` callback sets the Track 0 entry's start and end before Spine computes that delay. Setting the last animation time to the start of the chosen window keeps earlier takes' events out of the first update. This preserves one `Attack` state, one impact relative to the trigger and the usual `0.10 s` mix into idle. The source clip contains all [seven windows](animation-sources.md#clips-and-dispatch).

[GlaiveFlight](/Sts2WD/scenes/realta/glaive_flight.gd) moves the existing prop and its lights to the enemy. Each attack samples the current speed preference at its trigger. Fast playback brings contact to the command's wait cap of `0.25 s`. Instant mode keeps the shortened motion without adding a wait. Frames crossing the hit sample the contact pose once. When slow frames would skip the embedded pose and follow-through, the next samples retain the shaft recoil, exit, turn and catch. The track resumes from its original clock before each update to preserve the queue. A throw already carries its impact. For a melee [Strike](/Sts2WDCode/Characters/Realta/Cards/RealtaStrike.cs), the enemy receives the native gold stab or slash according to the same take the actor drew. Other characters borrowing these cards keep the generic slash.

## Character select, rest site, and combat UI

- **Character select ([char_select_bg_realta.tscn](/Sts2WD/scenes/realta/char_select_bg_realta.tscn), `mount_mode = "aspect_cover"`):** Keeps `Background` (`char_select_bg.png`) and mounts a `SpineSprite` overlay (`realta_select_atlas`) with `NSpineAutoPlayer` attached when running inside the game. The select skeleton exposes exactly one looping `"animation"` clip (`8.00 s`) to satisfy `NSpineAutoPlayer._Ready()`, dynamically matching `AspectRatioContainer` cover scaling across `16:9`, `16:10`, and `3:2`.
- **Rest site ([rest_site.tscn](/Sts2WD/scenes/realta/rest_site.tscn)):** Retains the 4-layer Stage-Inpaint seated mesh (`realta_rest.gd`) under `ControlRoot/Visuals`. The shared [rest-site lighting bridge](/Sts2WDCode/Characters/RestSiteLightingBridge.cs) dispatches `play_variant` (`overgrowth_loop`, `underdocks_loop`, `hive_loop`, `glory_loop`) with synchronized campfire flicker and `set_light_off` on `HideFlameGlow`.
- **Energy counter:** [RealtaEnergyCounterAppearance.cs](/Sts2WDCode/Characters/Realta/RealtaEnergyCounterAppearance.cs) customizes `NEnergyCounter` for Realta; see [Energy counter](ui-assets.md#lower-left-combat-energy-counter).
