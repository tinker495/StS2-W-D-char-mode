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

public sealed class ErenilAlmightyLight() : ErenilCard(0, CardType.Skill, CardRarity.Rare, TargetType.Self)
{
    protected override IEnumerable<CardKeyword> CardKeywords => [CardKeyword.Exhaust];

    protected override IEnumerable<IHoverTip> ExtraHoverTips => base.ExtraHoverTips.Concat(ErenilPrayerCommand.HoverTips);

    protected override async Task Play(PlayerChoiceContext context, CardPlay play, bool empowered)
    {
        await ErenilPrayerCommand.Pray(context, Owner);
        var draw = PileType.Draw.GetPile(Owner);
        var hand = PileType.Hand.GetPile(Owner);
        while (hand.Cards.Count < CardPile.MaxCardsInHand && !CombatManager.Instance.IsOverOrEnding)
        {
            var next = draw.Cards.OfType<ErenilCard>().FirstOrDefault(card => card.IsConsecrated);
            if (next is null)
            {
                if (!PileType.Discard.GetPile(Owner).Cards.OfType<ErenilCard>().Any(card => card.IsConsecrated)) break;
                await CardPileCmd.Shuffle(context, Owner);
                next = draw.Cards.OfType<ErenilCard>().FirstOrDefault(card => card.IsConsecrated);
                if (next is null) break;
            }
            await CardPileCmd.Add(next, PileType.Draw, CardPilePosition.Top);
            if (!(await CardPileCmd.Draw(context, 1m, Owner)).Any()) break;
        }
    }

    protected override void OnUpgrade()
    {
        AddKeyword(CardKeyword.Retain);
    }
}
