using MegaCrit.Sts2.Core.Combat;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.Entities.Powers;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Models;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public sealed class ErenilAggravationPower : ErenilPower
{
    private HashSet<PowerModel> _pausedTicks = [];
    public override PowerType Type => PowerType.Debuff;
    public override PowerStackType StackType => PowerStackType.None;

    protected override void DeepCloneFields()
    {
        base.DeepCloneFields();
        _pausedTicks = [];
    }

    public override bool TryModifyPowerAmountReceived(PowerModel canonicalPower, Creature target, decimal amount,
        Creature? applier, out decimal modifiedAmount)
    {
        modifiedAmount = amount;
        if (target != Owner || canonicalPower is not ErenilAggravationPower || amount <= 0) return false;
        modifiedAmount = 0;
        return true;
    }

    private void PauseDurations()
    {
        foreach (var power in Owner.Powers.Where(power => power != this && power.TypeForCurrentAmount == PowerType.Debuff))
        {
            if (power.SkipNextDurationTick) continue;
            power.SkipNextDurationTick = true;
            _pausedTicks.Add(power);
        }
    }

    public override async Task BeforeSideTurnStart(PlayerChoiceContext context, CombatSide side,
        IReadOnlyList<Creature> participants, ICombatState combatState)
    {
        // This edge precedes native side-start effects and works with extra player
        // turns: another player's turn must not expire the applying player's debuff.
        if (Applier != null && participants.Contains(Applier))
        {
            await PowerCmd.Remove(this);
            return;
        }
        PauseDurations();
    }
    public override Task BeforeSideTurnEnd(PlayerChoiceContext context, CombatSide side, IEnumerable<Creature> participants)
    {
        PauseDurations();
        return Task.CompletedTask;
    }
    public override Task AfterRemoved(Creature owner)
    {
        foreach (var power in _pausedTicks) power.SkipNextDurationTick = false;
        _pausedTicks.Clear();
        return Task.CompletedTask;
    }
}
