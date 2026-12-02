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
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Models.Powers;
using MegaCrit.Sts2.Core.ValueProps;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public sealed class ErenilSunshine() : ErenilCard(0, CardType.Skill, CardRarity.Rare, TargetType.Self)
{
    public override bool IsConsecrated => true;
    protected override IEnumerable<CardKeyword> CardKeywords => [CardKeyword.Exhaust];
    protected override IEnumerable<IHoverTip> ExtraHoverTips => base.ExtraHoverTips.Concat(ErenilPrayerCommand.HoverTips);

    protected override async Task Play(PlayerChoiceContext context, CardPlay play, bool empowered)
    {
        if (IsUpgraded) await ErenilPrayerCommand.Pray(context, Owner);
        var cards = PileType.Exhaust.GetPile(Owner).Cards.OfType<ErenilCard>().Where(card => card.IsConsecrated).Cast<CardModel>().ToList();
        await CardPileCmd.Add(cards, PileType.Hand);
    }
}
