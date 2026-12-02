using MegaCrit.Sts2.Core.CardSelection;
using MegaCrit.Sts2.Core.Combat;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.Entities.Powers;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Hooks;
using MegaCrit.Sts2.Core.HoverTips;
using MegaCrit.Sts2.Core.Localization.DynamicVars;
using MegaCrit.Sts2.Core.Localization;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Models.Powers;
using MegaCrit.Sts2.Core.ValueProps;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public sealed class ErenilFamiliarPower : ErenilPower
{
    public override PowerStackType StackType => PowerStackType.Single;
    public bool ReturnExhaust { get; set; }
    public override LocString Description
    {
        get
        {
            var description = base.Description;
            description.Add("ReturnExhaust", ReturnExhaust);
            return description;
        }
    }
    public override CardLocation ModifyCardPlayResultLocation(CardModel card, bool isAutoPlay, ResourceInfo resources, CardLocation location)
    {
        if (card.Owner.Creature != Owner) return location;
        if (location.pileType == PileType.Discard || (ReturnExhaust && location.pileType == PileType.Exhaust))
            location.pileType = PileType.Hand;
        return location;
    }
    public override async Task AfterModifyingCardPlayResultLocation(CardModel card, CardLocation location)
    {
        if (card.Owner.Creature == Owner) await PowerCmd.Remove(this);
    }
}
