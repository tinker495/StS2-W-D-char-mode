using MegaCrit.Sts2.Core.HoverTips;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.Entities.Relics;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Localization.DynamicVars;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public sealed class ErenilSanguineBrand : ErenilRelic
{
    public override RelicRarity Rarity => RelicRarity.Starter;
    protected override IEnumerable<IHoverTip> ExtraHoverTips => [HoverTipFactory.FromKeyword(ErenilKeywords.Mana), HoverTipFactory.FromPower<ErenilBloodPower>()];
    protected override IEnumerable<DynamicVar> CanonicalVars => [new DynamicVar("Blood", 7)];
    internal void ShowTrigger() => Flash();
    public override async Task AfterPlayerTurnStart(PlayerChoiceContext context, Player player)
    {
        if (player != Owner) return;
        decimal missing = DynamicVars["Blood"].BaseValue - (Owner.Creature.GetPower<ErenilBloodPower>()?.Amount ?? 0);
        if (missing <= 0) return;
        Flash();
        await ErenilResources.GainBlood(context, Owner, missing);
    }
}
