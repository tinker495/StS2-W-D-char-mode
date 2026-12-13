using Godot;
using MegaCrit.Sts2.Core.Combat;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Commands.Builders;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.HoverTips;

namespace Sts2WD.Sts2WDCode.Characters.Realta;

// Payment is captured before refund hooks; all replays share that original decision.
public abstract class RealtaSpellCard(int cost, CardType type, CardRarity rarity, TargetType target)
    : RealtaCard(cost, type, rarity, target)
{
    public bool SpellActive { get; private set; }
    protected override IEnumerable<IHoverTip> ExtraHoverTips => [HoverTipFactory.FromKeyword(RealtaKeywords.Spell)];

    // Called from the effect branch. Some skills have an additional
    // condition that can only be checked after the base effect resolves.
    protected void PlaySpellCast()
    {
        if (Owner.Character is Realta && Owner.Creature.IsAlive && !CombatManager.Instance.IsOverOrEnding)
            Owner.Creature.GetCreatureNode()?.SetAnimationTrigger(Realta.SpellCastTrigger);
    }

    protected AttackCommand CreateSpellAttack(CardPlay cardPlay)
    {
        var attack = DamageCmd.Attack(DynamicVars.Damage.BaseValue).FromCard(this, cardPlay);
        if (SpellActive && Owner.Character is Realta)
            attack.WithAttackerFx(PrepareSpellAttack)
                .WithHitFx("vfx/vfx_attack_slash")
                .SpawningHitVfxOnEachCreature();
        return attack;
    }

    private Node2D? PrepareSpellAttack()
    {
        // Each swing runs attacker FX after validating targets and immediately
        // before Attack. A multi-target swing still starts just one animation.
        Owner.Creature.GetCreatureNode()?.Visuals.Body.GetNodeOrNull<Node>("AttackMotion")?.Call("arm_spell");
        return null;
    }

    internal void CaptureSpell(int energySpent) =>
        SpellActive = Math.Max(0, Owner.PlayerCombatState!.Energy - Math.Max(0, energySpent)) == 0;
}
