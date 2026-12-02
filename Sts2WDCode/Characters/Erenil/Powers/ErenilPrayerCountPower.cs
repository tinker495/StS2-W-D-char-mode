using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public sealed class ErenilPrayerCountPower : ErenilPower
{
    public int ThisTurn { get; internal set; }
    public override Task AfterPlayerTurnStartEarly(PlayerChoiceContext context, Player player)
    {
        if (player.Creature == Owner) ThisTurn = 0;
        return Task.CompletedTask;
    }
}
