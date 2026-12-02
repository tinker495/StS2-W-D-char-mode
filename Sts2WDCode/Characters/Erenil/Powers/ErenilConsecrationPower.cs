using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Models;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public sealed class ErenilConsecrationPower : ErenilPower
{
    public int ThisTurn { get; internal set; }
    public override Task AfterPlayerTurnStartEarly(PlayerChoiceContext context, Player player)
    {
        if (player.Creature == Owner) ThisTurn = 0;
        return Task.CompletedTask;
    }
    public override Task AfterCardGeneratedForCombat(CardModel card, Player? creator)
    {
        if (card.Owner.Creature == Owner) ErenilConsecrationCommand.Synchronize(card);
        return Task.CompletedTask;
    }
}
