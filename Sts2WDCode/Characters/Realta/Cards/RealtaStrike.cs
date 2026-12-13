using Godot;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Localization.DynamicVars;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Models.Cards;
using MegaCrit.Sts2.Core.Nodes.Vfx;
using MegaCrit.Sts2.Core.ValueProps;

namespace Sts2WD.Sts2WDCode.Characters.Realta;

public sealed class RealtaStrike() : RealtaCard(1, CardType.Attack, CardRarity.Basic, TargetType.AnyEnemy)
{
    protected override HashSet<CardTag> CanonicalTags => [CardTag.Strike];
    protected override IEnumerable<DynamicVar> CanonicalVars => [new DamageVar(6m, ValueProp.Move)];

    protected override async Task OnPlay(PlayerChoiceContext choiceContext, CardPlay cardPlay)
    {
        ArgumentNullException.ThrowIfNull(cardPlay.Target, "cardPlay.Target");
        var attack = DamageCmd.Attack(DynamicVars.Damage.BaseValue).FromCard(this, cardPlay)
            .Targeting(cardPlay.Target);
        if (Owner.Character is Realta)
            attack.WithHitVfxNode(StrikeImpact);
        else
            attack.WithHitFx("vfx/vfx_attack_slash");
        await attack.Execute(choiceContext);
    }

    private Node2D? StrikeImpact(Creature target)
    {
        // The pose has already been drawn by the animator. The target cue
        // must follow that same choice without drawing a second variation.
        var motion = Owner.Creature.GetCreatureNode()?.Visuals.Body.GetNodeOrNull<Node>("AttackMotion");
        if (motion?.Call("is_thrust").AsBool() == true)
            return NStabVfx.Create(target, facingEnemies: true, VfxColor.Gold);

        VfxCmd.PlayOnCreatureCenter(target, "vfx/vfx_attack_slash");
        return null;
    }

    protected override void OnUpgrade() => DynamicVars.Damage.UpgradeValueBy(3m);
}
