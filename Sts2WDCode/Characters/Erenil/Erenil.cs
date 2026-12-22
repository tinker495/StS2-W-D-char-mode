using System.Runtime.CompilerServices;
using BaseLib.Abstracts;
using BaseLib.Patches.UI;
using Godot;
using MegaCrit.Sts2.Core.Animation;
using MegaCrit.Sts2.Core.Bindings.MegaSpine;
using MegaCrit.Sts2.Core.Combat;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Commands.Builders;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Characters;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Nodes.Vfx;
using MegaCrit.Sts2.Core.Saves;
using MegaCrit.Sts2.Core.Settings;
using MegaCrit.Sts2.Core.ValueProps;
using Sts2WD.Sts2WDCode.Extensions;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public class Erenil : PlaceholderCharacterModel
{
    // A card that strikes each enemy in turn still sends a single wave.
    private static readonly ConditionalWeakTable<CardPlay, object> Swept = new();

    public const string CharacterId = "Erenil";

    public static readonly Color Color = new("e37155");

    public override Color NameColor => Color;
    public override Color DreadNameColor => new("ffac63c0");
    public override Color DialogueColor => new("562027");
    public override VfxColor SpeechBubbleColor => VfxColor.Red;
    public override Color MapDrawingColor => new("963c35");
    public override Color RemoteTargetingLineColor => new("ff9664");
    public override Color RemoteTargetingLineOutline => new("641a22");
    public override Color EnergyLabelOutlineColor => new("400e18");
    public override CharacterGender Gender => CharacterGender.Neutral;
    public override int StartingHp => 66;

    public override IEnumerable<CardModel> StartingDeck => [
        ModelDb.Card<ErenilStrike>(), ModelDb.Card<ErenilStrike>(),
        ModelDb.Card<ErenilStrike>(), ModelDb.Card<ErenilStrike>(),
        ModelDb.Card<ErenilDefend>(), ModelDb.Card<ErenilDefend>(),
        ModelDb.Card<ErenilDefend>(), ModelDb.Card<ErenilDefend>(),
        ModelDb.Card<ErenilRitualDagger>(), ModelDb.Card<ErenilFrostbite>()
    ];

    public override IReadOnlyList<RelicModel> StartingRelics => [ModelDb.Relic<ErenilImmortalBlood>()];

    public override Task AfterCurrentHpChanged(Creature creature, decimal delta) => ErenilResources.HpChanged(creature, delta);
    public override Task BeforeSideTurnStart(PlayerChoiceContext context, CombatSide side,
        IReadOnlyList<Creature> participants, ICombatState combatState)
    {
        foreach (var creature in participants)
            if (creature.Player is { Character: Erenil } player) ErenilResources.StartTurn(player);
        return Task.CompletedTask;
    }

    public override CardPoolModel CardPool => ModelDb.CardPool<ErenilCardPool>();
    public override RelicPoolModel RelicPool => ModelDb.RelicPool<ErenilRelicPool>();
    public override PotionPoolModel PotionPool => ModelDb.PotionPool<ErenilPotionPool>();

    // Cue times belong to the in-game Spine tracks, including cards from other pools.
    public override float AttackAnimDelay => ErenilCues.Contact(ErenilCues.Attack);
    public override float CastAnimDelay => ErenilCues.Contact(ErenilCues.Cast);
    public override float DeathAnimTime => 1.53f;

    // The Architect shuffles a fresh list and divides the score across its five impacts.
    public override List<string> GetArchitectAttackVfx() =>
        [VfxCmd.slashPath, VfxCmd.bloodyImpactPath, VfxCmd.dramaticStabPath,
            VfxCmd.flyingSlashPath, VfxCmd.bloodyImpactPath];

    protected override List<(AnimState, string)> AnimationStates =>
    [
        ..base.AnimationStates.Where(state => state.Item2 != ErenilCues.PowerUp),
        (new AnimState("flood"), ErenilCues.Flood),
        (new AnimState("guard"), ErenilCues.Guard),
        (new AnimState("offer"), ErenilCues.Offering),
        (new AnimState("focus"), ErenilCues.Focus),
        (new AnimState("pray"), ErenilCues.Pray),
        (new AnimState("invoke"), ErenilCues.PowerUp),
        (new AnimState("consecrate"), ErenilCues.Consecrate),
        (new AnimState("eclipse"), ErenilCues.Eclipse),
        (new AnimState("exalt"), ErenilCues.SolarWedge)
    ];

    public override CreatureAnimator GenerateAnimator(MegaSprite controller, Creature creature)
    {
        var animator = base.GenerateAnimator(controller, creature);
        if ((controller.BoundObject as Node)?.GetNodeOrNull<Node>("Performance") is { } playback)
        {
            playback.Call("set_action_timing", Callable.From<string, Vector2>(clip => ActionTiming(clip, creature)));
            BindSolarWedge(playback, creature, animator);
        }
        return animator;
    }

    // The tracker coalesces both ends of a pile transfer, including silent removals.
    // The character model is shared, so the previous pose belongs to the combat sprite.
    private static void BindSolarWedge(Node playback, Creature creature, CreatureAnimator animator)
    {
        if (creature.Player is not { } owner) return;
        var tracker = CombatManager.Instance.StateTracker;
        (bool Present, bool Playing, bool Active)? previous = null;

        void Refresh(CombatState state)
        {
            if (state != creature.CombatState || owner.PlayerCombatState is not { } combat) return;
            // AllCards includes every combat pile and newly generated copies, never the run deck.
            bool present = combat.AllCards.Any(c => c is ErenilSolarWedge);
            bool playing = combat.PlayPile.Cards.Any(c => c is ErenilSolarWedge);
            bool active = creature.HasPower<ErenilSolarWedgePower>();
            if (previous == (present, playing, active)) return;

            // Raise the dagger during the native power-card flight. The light waits for application.
            if (previous is { Playing: false } last && creature.IsAlive && (playing || (active && !last.Active)))
                animator.SetTrigger(ErenilCues.SolarWedge);
            previous = (present, playing, active);
            playback.Call("set_solar_wedge", present, playing, active);
        }

        void Connect()
        {
            tracker.CombatStateChanged += Refresh;
            if (creature.CombatState is CombatState state) Refresh(state);
        }

        playback.TreeEntered += Connect;
        playback.TreeExiting += () => tracker.CombatStateChanged -= Refresh;
        if (playback.IsInsideTree()) Connect();
    }

    // Send the rate and start offset together, sampling the preference once per action.
    // CreatureCmd halves these short waits in Fast and entirely skips them in Instant.
    private Vector2 ActionTiming(string clip, Creature creature)
    {
        float contact = clip switch
        {
            "attack" => AttackAnimDelay,
            "cast" => CastAnimDelay,
            "flood" => ErenilCues.Contact(ErenilCues.Flood),
            "pray" => .42f,
            "guard" => .155f,
            "offer" => .313f,
            "focus" => .328f,
            "invoke" or "consecrate" or "eclipse" => .45f,
            "exalt" => .436f,
            _ => 0f
        };
        var speed = SaveManager.Instance.PrefsSave.FastMode;
        if (speed == FastModeType.Instant) return new(2f, contact);

        float rate = speed == FastModeType.Fast ? 2f : 1f;
        // The victory scene calls TriggerAnim with a fixed 0.1 s wait for each swing.
        if (clip == "attack" && creature.Player?.RunState.CurrentRoom?.IsVictoryRoom == true)
            rate *= AttackAnimDelay / .1f;
        return new(rate, 0f);
    }

    private static Node? Playback(Creature creature) =>
        creature.GetCreatureNode()?.Body.GetNodeOrNull<Node>("Performance");

    private static void Perform(Creature creature, string gesture, ErenilTone tone, bool swell = false, bool named = false)
    {
        Playback(creature)?.Call("set_cue", (int)tone, swell, named);
        creature.GetCreatureNode()?.SetAnimationTrigger(gesture);
    }

    // The command waits on the gesture chosen here, before its first swing. One cost per
    // command, even when the native trigger repeats for every hit.
    public override Task BeforeAttack(AttackCommand command)
    {
        if (command.Attacker?.Player?.Character != this) return Task.CompletedTask;

        string gesture = command.ModelSource is ErenilCard card ? ErenilCues.Gesture(card) : ErenilCues.Attack;
        if (command.ModelSource is ErenilUnleashedMana && command.IsMultiTargeted) gesture = ErenilCues.Flood;
        if (gesture != ErenilCues.Attack)
        {
            command.WithAttackerAnim(gesture, ErenilCues.Contact(gesture));
            if (command.CardPlay is { } play && gesture is ErenilCues.Flood or ErenilCues.Eclipse
                && !Swept.TryAdd(play, this)) command.WithNoAttackerAnim();
        }

        if (Playback(command.Attacker) is { } playback)
        {
            bool offering = command.ModelSource is ErenilRitualDagger or ErenilBloodWave
                or ErenilHemorrhage or ErenilBurningBlood;
            bool swell = gesture == ErenilCues.Flood
                || (gesture == ErenilCues.Attack && command is { IsMultiTargeted: true, ModelSource: ErenilCard });
            var source = command.ModelSource as CardModel;
            playback.Call("set_cue", (int)(source is null ? ErenilTone.Blood : ErenilCues.Tone(source)), swell,
                source is not null && ErenilCues.HasOwnShape(source));
            playback.Call("prepare_attack", offering);
        }
        return Task.CompletedTask;
    }

    // The bolt is still in the air when the stolen life starts back to his chest.
    public override Task AfterAttack(PlayerChoiceContext choiceContext, AttackCommand command)
    {
        if (command.ModelSource is ErenilLifeDrain && command.Attacker is { IsAlive: true, Player.Character: Erenil }
            && command.Results.Any(hit => hit.Any(result => result.UnblockedDamage > 0))
            && !CombatManager.Instance.IsOverOrEnding)
            Perform(command.Attacker, ErenilCues.Focus, ErenilTone.Blood);
        return Task.CompletedTask;
    }

    public override Task BeforeCardPlayed(CardPlay play)
    {
        if (play.Player?.Character != this || !play.Player.Creature.IsAlive || CombatManager.Instance.IsOverOrEnding)
            return Task.CompletedTask;

        // AttackCommand owns the native impacts. Solar Wedge waits for the combat copy to enter play.
        if (play.Card is ErenilCard and not ErenilSolarWedge && play.Card.Type is CardType.Skill or CardType.Power)
        {
            string gesture = ErenilCues.Gesture(play.Card);
            Perform(play.Player.Creature, gesture, ErenilCues.Tone(play.Card),
                gesture == ErenilCues.Flood, ErenilCues.HasOwnShape(play.Card));
        }
        else Playback(play.Player.Creature)?.Call("set_cue", (int)ErenilTone.Blood, false, false);
        return Task.CompletedTask;
    }

    public override Task AfterDamageReceived(PlayerChoiceContext choiceContext, Creature target, DamageResult result,
        ValueProp props, Creature? dealer, CardModel? cardSource)
    {
        // Penetrating hits already play Hit. Spending HP for blood magic is not an incoming blow.
        if (target.Player?.Character == this && target.IsAlive && target != dealer
            && props.IsCardOrMonsterMove() && !props.HasFlag(ValueProp.SkipHurtAnim)
            && result is { WasFullyBlocked: true, BlockedDamage: > 0, UnblockedDamage: 0, OverkillDamage: 0 }
            && !CombatManager.Instance.IsOverOrEnding)
            Perform(target, ErenilCues.Guard, ErenilTone.Blood);
        return Task.CompletedTask;
    }

    public override RelicIconData CustomYummyCookie => new(
        "erenil_yummy_cookie.png".BigRelicImagePath(),
        "erenil_yummy_cookie.png".RelicImagePath(),
        "erenil_yummy_cookie_outline.png".RelicImagePath());
    public override string CustomArmPointingTexturePath => "erenil/hands/point.png".CharacterUiPath();
    public override string CustomArmRockTexturePath => "erenil/hands/rock.png".CharacterUiPath();
    public override string CustomArmPaperTexturePath => "erenil/hands/paper.png".CharacterUiPath();
    public override string CustomArmScissorsTexturePath => "erenil/hands/scissors.png".CharacterUiPath();
    public override string CustomCharacterSelectTransitionPath => "res://Sts2WD/materials/erenil/eclipse.tres";
    public override string CustomTrailPath => ErenilBloodTrail.ScenePath;
    public override string CustomEnergyCounterPath => "res://Sts2WD/scenes/erenil/energy_counter.tscn";
    public override string CustomVisualPath => "res://Sts2WD/scenes/erenil/combat.tscn";
    public override string CustomMerchantAnimPath => "res://Sts2WD/scenes/erenil/merchant.tscn";
    public override string CustomCharacterSelectBg => "res://Sts2WD/scenes/erenil/char_select_bg_erenil.tscn";
    public override string CustomIconPath => "res://Sts2WD/scenes/erenil/portrait.tscn";
    public override string CustomIconOutlineTexturePath => "erenil/character_icon_outline.png".CharacterUiPath();
    public override string CustomRestSiteAnimPath => "res://Sts2WD/scenes/erenil/rest_site.tscn";
    public override string CustomIconTexturePath => "erenil/character_icon.png".CharacterUiPath();
    public override string CustomCharacterSelectIconPath => "erenil/char_select.png".CharacterUiPath();
    public override string CustomCharacterSelectLockedIconPath => "erenil/char_select_locked.png".CharacterUiPath();
    public override string CustomMapMarkerPath => "erenil/map_marker.png".CharacterUiPath();
}
