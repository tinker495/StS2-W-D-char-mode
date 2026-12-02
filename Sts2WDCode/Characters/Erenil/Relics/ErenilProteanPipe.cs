using MegaCrit.Sts2.Core.Entities.Relics;
using MegaCrit.Sts2.Core.HoverTips;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public sealed class ErenilProteanPipe : ErenilRelic
{
    private bool _used;
    public override RelicRarity Rarity => RelicRarity.Rare;
    protected override IEnumerable<IHoverTip> ExtraHoverTips => ErenilPrayerCommand.HoverTips;
    public override Task BeforeCombatStart()
    {
        _used = false;
        return Task.CompletedTask;
    }
    public override bool TryRedirectPrayerToHand()
    {
        if (_used) return false;
        _used = true;
        Flash();
        return true;
    }
}
