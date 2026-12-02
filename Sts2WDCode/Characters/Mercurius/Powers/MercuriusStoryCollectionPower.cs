using MegaCrit.Sts2.Core.Entities.Powers;
using MegaCrit.Sts2.Core.HoverTips;
using MegaCrit.Sts2.Core.Localization;

namespace Sts2WD.Sts2WDCode.Characters.Mercurius;

public sealed class MercuriusStoryCollectionPower : MercuriusPower
{
    public bool UpgradeReenactedCards { get; internal set; }
    public override PowerStackType StackType => PowerStackType.None;
    public override LocString Description => new("powers", Id.Entry +
        (UpgradeReenactedCards ? ".upgradedDescription" : ".description"));
    protected override IEnumerable<IHoverTip> ExtraHoverTips => [HoverTipFactory.FromKeyword(MercuriusKeywords.Reenact)];
}
