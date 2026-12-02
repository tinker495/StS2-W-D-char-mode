using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.HoverTips;
using MegaCrit.Sts2.Core.Localization.DynamicVars;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Models.Powers;
using MegaCrit.Sts2.Core.ValueProps;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public sealed class ErenilCrownOfRadiance() : ErenilCard(1, CardType.Power, CardRarity.Rare, TargetType.Self)
{
    protected override IEnumerable<DynamicVar> CanonicalVars => [new DynamicVar("Amount", 1m)];
    protected override IEnumerable<IHoverTip> ExtraHoverTips => base.ExtraHoverTips.Concat(IsUpgraded
        ? ErenilPrayerCommand.HoverTips : [HoverTipFactory.FromCard<ErenilRadiance>()]);
    protected override async Task Play(PlayerChoiceContext context, CardPlay play, bool empowered)
    {
        await PowerCmd.Apply<ErenilCrownOfRadiancePower>(context, Owner.Creature, DynamicVars["Amount"].BaseValue, Owner.Creature, this);
        if (IsUpgraded) await ErenilPrayerCommand.Pray(context, Owner);
    }
}
