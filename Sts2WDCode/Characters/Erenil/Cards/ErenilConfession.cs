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

public sealed class ErenilConfession() : ErenilCard(1, CardType.Skill, CardRarity.Uncommon, TargetType.Self)
{
    protected override IEnumerable<DynamicVar> CanonicalVars => [new DynamicVar("Cards", 3m)];
    protected override IEnumerable<IHoverTip> ExtraHoverTips => base.ExtraHoverTips.Concat([HoverTipFactory.FromKeyword(CardKeyword.Exhaust)]);

    protected override async Task Play(PlayerChoiceContext context, CardPlay play, bool empowered)
    {
        var cards = PileType.Draw.GetPile(Owner).Cards.Take(DynamicVars["Cards"].IntValue).ToList();
        foreach (var card in cards)
            if (card.Pile?.Type == PileType.Draw) await CardCmd.Exhaust(context, card);
        var available = cards.Where(card => card.Pile?.Type == PileType.Exhaust).ToList();
        if (available.Count == 0) return;
        var selected = (await CardSelectCmd.FromSimpleGrid(context, available, Owner, new CardSelectorPrefs(SelectionScreenPrompt, 1))).FirstOrDefault();
        if (selected?.Pile?.Type == PileType.Exhaust) await CardPileCmd.Add(selected, PileType.Hand);
    }

    protected override void OnUpgrade()
    {
        DynamicVars["Cards"].UpgradeValueBy(2m);
    }
}
