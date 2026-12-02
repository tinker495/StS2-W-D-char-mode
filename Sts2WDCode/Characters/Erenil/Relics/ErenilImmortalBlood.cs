using MegaCrit.Sts2.Core.HoverTips;
using MegaCrit.Sts2.Core.Entities.Relics;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public sealed class ErenilImmortalBlood : ErenilRelic
{
    public override RelicRarity Rarity => RelicRarity.Starter;
    protected override IEnumerable<IHoverTip> ExtraHoverTips => [HoverTipFactory.FromKeyword(ErenilKeywords.Mana)];
    internal void ShowTrigger() => Flash();
}
