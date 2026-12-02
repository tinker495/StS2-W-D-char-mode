using MegaCrit.Sts2.Core.Combat;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.Entities.Powers;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.HoverTips;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Models.Powers;
using MegaCrit.Sts2.Core.ValueProps;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public sealed class ErenilHolyStarPower : ErenilPower
{
    protected override IEnumerable<IHoverTip> ExtraHoverTips => ErenilPrayerCommand.HoverTips;
    private bool _used;
    public override Task AfterPlayerTurnStartEarly(PlayerChoiceContext context, Player player)
    {
        if (player.Creature == Owner) _used = false;
        return Task.CompletedTask;
    }
    public override async Task AfterPrayer(PlayerChoiceContext context, IReadOnlyList<CardModel> generated)
    {
        if (_used) return;
        _used = true;
        await CardPileCmd.Draw(context, Amount, Owner.Player!);
    }
}
