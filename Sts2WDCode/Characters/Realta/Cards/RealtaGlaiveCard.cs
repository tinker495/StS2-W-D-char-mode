using Godot;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.HoverTips;

namespace Sts2WD.Sts2WDCode.Characters.Realta;

public abstract class RealtaGlaiveCard(CardRarity rarity)
    : RealtaCard(1, CardType.Attack, rarity, TargetType.AnyEnemy)
{
    protected override IEnumerable<IHoverTip> ExtraHoverTips => [HoverTipFactory.FromKeyword(RealtaKeywords.Legacy)];

    protected sealed override async Task OnPlay(PlayerChoiceContext choiceContext, CardPlay cardPlay)
    {
        ArgumentNullException.ThrowIfNull(cardPlay.Target);
        var attack = DamageCmd.Attack(DynamicVars.Damage.BaseValue).FromCard(this, cardPlay)
            .Targeting(cardPlay.Target);
        // The moving blade carries its own impact to the target. Characters
        // borrowing this card still need the ordinary hit effect.
        if (Owner.Character is Realta)
            attack.WithAttackerFx(() => AimGlaive(cardPlay.Target));
        else
            attack.WithHitFx("vfx/vfx_attack_slash");

        await attack.Execute(choiceContext);
    }

    private Node2D? AimGlaive(Creature target)
    {
        // AttackCommand runs attacker FX immediately before each actual Attack trigger,
        // after target validation. The existing Spine prop travels with its own ribbons.
        var motion = Owner.Creature.GetCreatureNode()?.Visuals.Body.GetNodeOrNull<Node>("AttackMotion");
        if (motion != null && target.GetCreatureNode()?.Visuals.VfxSpawnPosition is { } marker)
            motion.Call("aim_glaive", marker);
        return null;
    }
}
