using BaseLib.Abstracts;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.HoverTips;

namespace Sts2WD.Sts2WDCode.Characters.Mercurius;

public sealed class MercuriusHistoricalRecord() : MercuriusCard(1, CardType.Power, CardRarity.Ancient, TargetType.Self), ITomeCard
{
    public override bool CanBeGeneratedInCombat => false;
    protected override IEnumerable<IHoverTip> ExtraHoverTips => [HoverTipFactory.FromKeyword(MercuriusKeywords.Reenact)];
    protected override async Task OnPlay(PlayerChoiceContext context, CardPlay play)
    {
        var power = await PowerCmd.Apply<MercuriusHistoricalRecordPower>(context, Owner.Creature, 1, Owner.Creature, this);
        if (power is not null && IsUpgraded) power.UpgradedSelections++;
    }
    protected override void OnUpgrade() => EnergyCost.UpgradeBy(-1);
}
