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

public sealed class ErenilLordOfTheSkyPower : ErenilPower
{
    protected override IEnumerable<IHoverTip> ExtraHoverTips => ErenilPrayerCommand.HoverTips;
    public override Task AfterPrayer(PlayerChoiceContext context, IReadOnlyList<CardModel> generated) => PlayerCmd.GainEnergy(Amount, Owner.Player!);
    public override Task AfterConsecration(PlayerChoiceContext context) => PlayerCmd.GainEnergy(Amount, Owner.Player!);
}
