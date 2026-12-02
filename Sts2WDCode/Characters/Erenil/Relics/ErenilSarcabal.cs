using MegaCrit.Sts2.Core.HoverTips;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Relics;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Localization.DynamicVars;
using MegaCrit.Sts2.Core.ValueProps;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public sealed class ErenilSarcabal : ErenilRelic
{
    private bool _used;
    public override RelicRarity Rarity => RelicRarity.Common;
    protected override IEnumerable<IHoverTip> ExtraHoverTips => [HoverTipFactory.FromKeyword(ErenilKeywords.Mana)];
    protected override IEnumerable<DynamicVar> CanonicalVars => [new BlockVar(10, ValueProp.Unpowered)];
    public override Task BeforeCombatStart()
    {
        _used = false;
        return Task.CompletedTask;
    }
    internal async Task AfterManaSpent(PlayerChoiceContext context)
    {
        if (_used) return;
        _used = true;
        Flash();
        await CreatureCmd.GainBlock(Owner.Creature, DynamicVars.Block, null);
    }
}
