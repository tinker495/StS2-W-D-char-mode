using BaseLib.Abstracts;
using BaseLib.Utils.NodeFactories;
using Godot;
using MegaCrit.Sts2.Core.Animation;
using MegaCrit.Sts2.Core.Bindings.MegaSpine;
using MegaCrit.Sts2.Core.Combat;
using MegaCrit.Sts2.Core.Entities.Characters;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Modding;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Saves;
using MegaCrit.Sts2.Core.Settings;
using MegaCrit.Sts2.Core.ValueProps;
using Sts2WD.Sts2WDCode.Extensions;

namespace Sts2WD.Sts2WDCode.Characters.Realta;

public class Realta : PlaceholderCharacterModel
{
    public const string CharacterId = "Realta";
    internal const string SpellCastTrigger = "SpellCast";
    private const string GuardTrigger = "Guard";

    public static readonly Color Color = new("e76f51");

    public override Color NameColor => Color;
    public override Color EnergyLabelOutlineColor => new("4a160f");
    public override CharacterGender Gender => CharacterGender.Neutral;
    public override int StartingHp => 70;

    public override IEnumerable<CardModel> StartingDeck => [
        ModelDb.Card<RealtaStrike>(),
        ModelDb.Card<RealtaStrike>(),
        ModelDb.Card<RealtaStrike>(),
        ModelDb.Card<RealtaStrike>(),
        ModelDb.Card<RealtaDefend>(),
        ModelDb.Card<RealtaDefend>(),
        ModelDb.Card<RealtaDefend>(),
        ModelDb.Card<RealtaDefend>(),
        ModelDb.Card<RealtaFlyingGlaive>(),
        ModelDb.Card<RealtaTempering>()
    ];

    public override IReadOnlyList<RelicModel> StartingRelics =>
    [
        ModelDb.Relic<RealtaBronzeWatchdog>()
    ];

    public override CardPoolModel CardPool => ModelDb.CardPool<RealtaCardPool>();
    public override RelicPoolModel RelicPool => ModelDb.RelicPool<RealtaRelicPool>();
    public override PotionPoolModel PotionPool => ModelDb.PotionPool<RealtaPotionPool>();

    // All attack takes share the attack_hit Spine event.
    public override float AttackAnimDelay => 0.54f;

    // Multiple players can share a character model. Register it once and
    // dispatch to the creature that actually received the hit.
    internal static void RegisterCombatHooks() => ModHelper.SubscribeForCombatStateHooks("Sts2WD.Realta",
        combat => combat.Players.Select(p => p.Character).OfType<Realta>().Distinct());

    public override Task AfterDamageReceived(PlayerChoiceContext choiceContext, Creature target, DamageResult result,
        ValueProp props, Creature? dealer, CardModel? cardSource)
    {
        // CreatureCmd already plays Hit on penetration. WasFullyBlocked alone also
        // covers a zero-damage move against a creature with Block remaining.
        if (target.Player?.Character == this && target.IsAlive && target != dealer
            && props.IsCardOrMonsterMove() && !props.HasFlag(ValueProp.SkipHurtAnim)
            && result is { WasFullyBlocked: true, BlockedDamage: > 0, UnblockedDamage: 0, OverkillDamage: 0 }
            && !CombatManager.Instance.IsOverOrEnding)
            target.GetCreatureNode()?.SetAnimationTrigger(GuardTrigger);
        return Task.CompletedTask;
    }

    private float AttackRate()
    {
        // Read the preference at the trigger, including after a mid-combat change.
        // CreatureCmd.TriggerAnim caps the fast wait at a quarter second.
        return SaveManager.Instance.PrefsSave.FastMode == FastModeType.Normal
            ? 1f : AttackAnimDelay / Math.Min(AttackAnimDelay * 0.5f, 0.25f);
    }

    // The body reaches its fallen pose by 1.66 s; hair and clothing settle through 2.20 s.
    public override float DeathAnimTime => 1.66f;

    public override string CustomVisualPath => "res://Sts2WD/scenes/realta/combat.tscn";
    public override string CustomRestSiteAnimPath => "res://Sts2WD/scenes/realta/rest_site.tscn";
    public override string CustomMerchantAnimPath => "res://Sts2WD/scenes/realta/merchant.tscn";
    public override string CustomCharacterSelectBg => "res://Sts2WD/scenes/realta/char_select_bg_realta.tscn";

    public override CreatureAnimator GenerateAnimator(MegaSprite controller, Creature creature)
    {
        // Keep the shuffle on the sprite. The character model and skeleton data are shared.
        (controller.BoundObject as Node)?.GetNodeOrNull<Node>("AttackMotion")
            ?.Call("enable_variation", Callable.From<float>(AttackRate));
        var idle = new AnimState("idle_loop", isLooping: true);
        var die = new AnimState("die");
        var relaxed = new AnimState("relaxed_loop", isLooping: true);
        var animator = new CreatureAnimator(idle, controller);
        animator.AddAnyState("Idle", idle);
        animator.AddAnyState("Relaxed", relaxed);
        animator.AddAnyState("Dead", die);

        foreach (var (state, trigger) in new (AnimState State, string Trigger)[]
        {
            (new AnimState("attack"), "Attack"),
            (new AnimState("guard"), GuardTrigger),
            (new AnimState("hurt"), "Hit"),
            // Borrowed cards also send the game's generic cast and power-up triggers.
            (new AnimState("cast"), SpellCastTrigger),
        })
        {
            state.AddNextState(idle);
            animator.AddAnyState(trigger, state);
        }

        return animator;
    }

    public override Control CustomIcon
    {
        get
        {
            var icon = NodeFactory<Control>.CreateFromResource(CustomIconTexturePath);
            icon.SetAnchorsAndOffsetsPreset(Control.LayoutPreset.FullRect);
            return icon;
        }
    }
    public override string CustomIconTexturePath => "realta/character_icon.png".CharacterUiPath();
    public override string CustomIconOutlineTexturePath => "realta/character_icon_outline.png".CharacterUiPath();
    public override string CustomCharacterSelectIconPath => "realta/char_select.png".CharacterUiPath();
    public override string CustomCharacterSelectLockedIconPath => "realta/char_select_locked.png".CharacterUiPath();
    public override string CustomMapMarkerPath => "realta/map_marker.png".CharacterUiPath();
}
