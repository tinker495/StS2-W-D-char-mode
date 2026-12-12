# Erenil Card Integration

## Native baseline

The runtime target is installed StS2 v0.111.1, commit `cc1f9462ca6c602e88f83f3bd7e2d084d4d4f8d7`, DLL SHA256 `3FB1FA1BF0249087B706A5D0F062A60579E2F5B08DF4EE477DDD6F2607F654D5`. Resolve sources through `dev.ps1 api -Type <fully-qualified-type>` against the installed DLL. The implementation's native integration was also inspected against v0.114.0 (`a7b9a9c0`); compiling and running against v0.111.1 is required for the selected installation. Weak duration, temporary Strength expiry and Unsettling Lamp's amplification extension points were rechecked against v0.111.1. These observations explain the integration choices; human-facing rules belong to [the design](erenil.md).

Product and preview-host dependencies use BaseLib 3.4.8, source commit `0f12dc5512bd48ff502d84d51dcc475239564ce8`, with its separately distributed CompatibilityHelper. BaseLib uses this helper to bridge native API versions, including the `SelectCharacter` and singleton-model differences. Its compatibility selection reads native `ReleaseInfoManager.SemVer`; standalone MegaDot hosts must receive the installed game's unmodified release metadata, otherwise the fallback version `999.999.999` incorrectly selects beta patches for v0.111.1. Keep the two project references and their lock files synchronized; changing acceptance assets still requires the authority specified in [test ownership](/docs/agents/test-ownership.md).

## Native extension points

- `CardModel.OnPlay`, native `DamageCmd`, `CreatureCmd`, `PowerCmd` and `CardPileCmd` retain attack, damage, block, exhaustion, draw and generated-card hooks. Mana payment precedes the card body; Consecration follows it in the shared `ErenilCard` lifecycle.
- Mana is an optional effect payment, not a playability requirement. `ErenilCard` keeps native `IsPlayable` behavior and passes the result of `SpendMana` into `Play`; Mana-only bodies may return without an effect while native energy payment, history, hooks and result-pile movement still occur. Native `MegaRichTextLabel` supports `RichTextPurple` and `RichTextGold`; authored descriptions use a separate purple Mana-effect body with a gold keyword prefix, and gold references elsewhere. Incantation removes both the Mana prefix and purple color when upgraded; Hemorrhage keeps its ordinary HP-loss/damage clause outside the colored bonus.
- `CardModel.MaxUpgradeLevel`, `CardCmd.Upgrade` and `PlayerCombatState.AllCards` support repeatable combat-only Consecration. `CombatState.CloneCard` preserves mutable fields through `ClonePreservingMutability`, so `ConsecrationApplied` follows clones. New and preview cards inherit only missing Consecrations. Previews use `UpgradeInternal` and `FinalizeUpgradeInternal` to avoid consuming real upgrade rewards.
- `CardSelectCmd.FromChooseACardScreen` supplies synchronized prayer selection. Generated cards enter through `AddGeneratedCardToCombat`; later positioning must not move a card back out of Exhaust if generation callbacks already exhausted it.
- `AttackIntent.DamageCalc` and recipient-specific `Hook.ModifyDamage` provide the intent snapshot. Native single-hit intent display truncates damage to an integer. Shadow Imitation stores every attack packet and hit count instead of depending on the local client's enemy-intent display target.
- Native `ModifyCardPlayCount` and autoplay paths preserve individual play callbacks. Repeated uses check and consume Mana separately.
- Native `Rend.ShouldCountPower` counts entries whose `TypeForCurrentAmount` is Debuff and excludes `ITemporaryPower` wrappers. Erenil uses this native definition rather than Althea's expanded harmful-effect definition.
- `AbstractModel.BeforePowerAmountChanged` precedes `ModifyPowerAmountGivenMultiplicative`. Spell Amplification spends Mana in the former and applies its multiplier in the latter. As in native `UnsettlingLamp`, temporary wrappers and their internal powers must not multiply the same application twice.
- `ExtraHoverTips` and `HoverTipFactory.FromCard<T>` register concrete prayer and shadow-token previews. Shared prayer outcomes have one finite preview list.
- `ErenilKeywords.Consecrate` uses BaseLib `KeywordProperties(AutoKeywordPosition.Before)` so every consecrated card displays its native gold keyword label. Remove authored leading Consecrate labels to avoid duplicate prefixes; mentions within effect sentences retain gold markup. Other authored keyword mentions use native `[gold]` tags without changing source wording or effect behavior.
- Shadow Theater uses native `AfterCardGeneratedForCombat` for all upgradable cards owned by the power's player, including off-color cards. It no longer upgrades existing Shadow Imitations or narrows generation to that token. Its upgrade grants native `Innate`, retaining cost 1. The generalized description references no fixed card, so the old Shadow Imitation preview is removed.

## Narrow compatibility extensions

### Aggravation

Native `WeakPower.AfterSideTurnEnd` and `VulnerablePower.AfterSideTurnEnd` tick duration on the Enemy side. Public `PowerModel.SkipNextDurationTick`, consumed by `PowerCmd.TickDownDuration`, pauses these counters without replacing their behavior. Aggravation removes itself in `BeforeSideTurnStart` for its applying player's next turn, preserving the intervening enemy expiry boundary.

`TemporaryStrengthPower.AfterSideTurnEnd`, `TemporaryDexterityPower.AfterSideTurnEnd` and `TemporaryFocusPower.AfterSideTurnEnd` instead directly restore their stat and remove their wrapper. They bypass `TickDownDuration`, and `PowerCmd.Remove` offers no cancellable expiry hook. `ErenilTemporaryDebuffExpiryPatch` suppresses only these callbacks for negative temporary stat effects on a creature with Aggravation, at that creature's expiry boundary. Positive temporary stats and other creatures retain native behavior. Suppressing all debuff callbacks would incorrectly suppress unrelated effects.

### Shadow Rift

Native `CreatureCmd.Heal` reaches `Creature.HealInternal` without a cancellable healing hook. `ErenilShadowRiftHealing` blocks positive healing only while the healed creature has `ErenilShadowRiftPower`. No global healing rule is replaced.

### Ancient rewards

`ArchaicTooth.TranscendenceUpgrades` and `TouchOfOrobas.RefinementUpgrades` use fixed native dictionaries without a content-registration API. Scoped postfixes add Erenil's card and starter-relic pairs, leaving native selection, upgrade and reward flows intact.

### Mana HUD

In v0.111.1, `NEnergyCounter` manages energy labels, darkening, gain particles and entrance/exit animations. Its private `OutlineColor` colors the label rather than the orb boundary; it has no Mana indicator extension. `ErenilManaBorder` uses BaseLib 3.4.8 `AddedNode<NEnergyCounter, ErenilManaBorder>` to append a decorative Control to the existing counter. The counter has no public bound-player accessor, so a cached field reference reads `_player` once when the overlay is created. No gameplay or energy-command patch is added.

The border listens to that creature's `PowerApplied`, `PowerIncreased`, `PowerDecreased` and `PowerRemoved` events, then reads `ErenilManaPower.Amount`. It refreshes on tree entry and disconnects on exit, without polling. The Control ignores mouse input and keyboard/controller focus. Its full-rect layout and the native `Layers/Layer1` transform supply the circle geometry. An 8-unit purple stroke, bright inner edge, dark separator and faint outer glow provide contrast. Keeping this Control outside `Layers` prevents the native zero-energy gray modulation from dimming the Mana indicator.

`ErenilManaPower.IsVisibleInternal` returns false through the native visibility extension point, hiding the power icon and its visible-power VFX without changing Mana ownership, payment or capacity. Card keyword tips and the energy-counter tip share the shortened Mana keyword description.

Native v0.111.1 `NEnergyCounter.OnHovered` shows only its private `_hoverTip`; it exposes no public tooltip-list extension. The existing AddedNode observes the counter's MouseEntered/MouseExited signals, defers its hover work until the native handler has run, reads the unchanged native Energy HoverTip through a cached field reference, and uses public `NHoverTipSet.Remove/CreateAndShow` to display Energy plus Mana. Native `HoverTip.GetHoverTipAlignment` keeps the group within viewport bounds. No additional Harmony patch or input-catching overlay is introduced. Erenil always exposes this explanation; other characters include it only while they hold Mana. Resource changes update that inclusion while hovering, and exit/removal disconnects signals and clears the owned tooltip group. Other counters without Mana retain native hover behavior.

## 설명과 선택 화면 연동

Shadow Curtain creates its copy while its original is still executing, before native `OnPlayWrapper` cleans up the original's energy modifiers. On v0.111.1, `SkillPotion.OnUse` calls `SetToFreeThisTurn`, which uses `CardEnergyCost.SetThisTurnOrUntilPlayed`; Mummified Hand's one-use reduction also expires when played. Call native `AfterCardPlayedCleanup` on the new Shadow Curtain copy so these already-consumed discounts cannot propagate to further copies. Preserve combat-duration costs, upgrades, enchantments and other cloned state. The original still receives its normal native cleanup; no cost-reset patch is added.

### Native numeric previews (v0.111.1)

`CardModel.UpdateDynamicVarPreview` already runs native `BlockVar` and `DamageVar.UpdateCardPreview` hooks for cards in the hand/play pile. A plain `{Block}`/`{Damage}` conversion reads the base value; `{Block:diff()}`/`{Damage:diff()}` selects the preview and native difference colors. Erenil descriptions use the latter rather than changing Frail, Vigor or other native modifiers.

Native `BodySlam.CanonicalVars` combines `CalculationBaseVar`, `ExtraDamageVar` and `CalculatedDamageVar.WithMultiplier`. Burning Blood follows that pattern to preview missing HP after its own HP payment, while its attack still reads actual missing HP after paying. The combat description selects the calculated damage; the collection description retains the authored phrase.

Shadow Imitation can store unequal intent packets; one native DamageVar cannot represent every packet. `ErenilShadowDamageVar` passes its native preview mode, target and hook flag to the token's packet formatter. Each packet uses native `DamageVar.UpdateCardPreview` and `diff()` formatting independently. Snapshot damage remains unchanged for execution and copies; cloning clears the derived description cache. This extension adds no damage-modifier implementation or Harmony patch.

The December 2026 sheet adds `ErenilWait` through native `CardMultiplayerConstraint.MultiplayerOnly`. Its selected enemy controls immediate block versus native `BlockNextTurnPower`, matching Shadow Walk; each living recipient uses the native block calculation exactly once. Asceticism uses `AfterPlayerTurnStart` after the character's `BeforeSideTurnStart` rolls HP-loss history forward. Prayer generation continues through `ErenilPrayerCommand`, including its native selection and card previews.

카드 설명은 공유 시트의 효과 열을 원문으로 사용합니다. 수치 변수 치환, 원작 키워드의 자동 표시와 사용자가 요청한 강조 외에는 구현상의 예외나 해설을 임의로 추가하지 않습니다. `전능한 빛`은 “기원합니다. 축성된 카드를 손이 가득 찰 때까지 뽑습니다.”로 표시하고, `이행된 운명`의 다른 동명 카드 선택 제외 조건은 설명에 덧붙이지 않습니다.

`그림자 모사`는 공격 의도가 아직 지정되지 않은 미리보기에서 “이 카드는 대상의 공격 의도와 같은 피해를 줍니다.”를 표시합니다. 공격 의도를 저장한 실제 토큰은 기존처럼 피해량과 횟수를 표시합니다. 피해 처리 자체는 바뀌지 않습니다.

### Agent integration reference

On StS2 v0.111.1, `CardModel.SelectionScreenPrompt` throws when `<model-id>.selectionScreenPrompt` is absent. `ErenilConfession` reached this property after exhausting its candidates, aborting the play action before selection. Register localized prompts for all three Erenil callers (`Confession`, `FulfilledFate`, `SolarEclipse`); retain native selection and pile commands.

Native Korean loss and run-history strings hardcode `{character}는`. Override only those entries in `ancients`, `encounters`, `events`, and `run_history`, preserving the v0.111.1 wording and using the native `IsMatchFormatter` to select 은 when the character argument contains 에레닐, otherwise 는. `LocManager.LoadLocFormatters` already registers this formatter. This works for both plain and color-tagged character names and introduces no formatter or Harmony patch. These overrides must be compared against native wording when updating the game version.
