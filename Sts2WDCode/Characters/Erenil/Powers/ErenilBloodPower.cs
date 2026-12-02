using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Rooms;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public sealed class ErenilBloodPower : ErenilPower
{
    public override async Task AfterCurrentHpChanged(Creature creature, decimal delta)
    {
        if (creature == Owner && delta < 0)
            await PowerCmd.ModifyAmount(new BlockingPlayerChoiceContext(), this, -Math.Min(-delta, Amount), Owner, null);
    }
    public override async Task AfterCombatEnd(CombatRoom room)
    {
        int remaining = Amount;
        await PowerCmd.Remove(this);
        if (remaining > 0 && Owner.Player is { } player)
            await ErenilResources.LoseHp(new BlockingPlayerChoiceContext(), player, remaining);
    }
}
