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

public sealed class ErenilSolarWedgePower : ErenilPower
{
    protected override IEnumerable<IHoverTip> ExtraHoverTips => ErenilPrayerCommand.HoverTips;
    public override async Task AfterPrayer(PlayerChoiceContext context, IReadOnlyList<CardModel> generated)
    {
        foreach (var original in generated)
            for (int i = 0; i < Amount; i++)
            {
                var copy = original.CreateClone();
                ErenilConsecrationCommand.Synchronize(copy);
                await CardPileCmd.AddGeneratedCardToCombat(copy, PileType.Hand, Owner.Player!);
            }
    }
}
