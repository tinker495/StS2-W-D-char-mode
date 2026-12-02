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

public sealed class ErenilRepentance() : ErenilCard(1, CardType.Skill, CardRarity.Uncommon, TargetType.Self)
{
    protected override IEnumerable<DynamicVar> CanonicalVars => [new DynamicVar("Cards", 5m)];
    protected override IEnumerable<IHoverTip> ExtraHoverTips => base.ExtraHoverTips.Concat(ErenilPrayerCommand.HoverTips).Append(HoverTipFactory.FromKeyword(CardKeyword.Exhaust));

    protected override async Task Play(PlayerChoiceContext context, CardPlay play, bool empowered)
    {
        await ErenilPrayerCommand.Pray(context, Owner);
        var candidates = PileType.Discard.GetPile(Owner).Cards.ToList();
        for (int i = 0; i < DynamicVars["Cards"].IntValue && candidates.Count > 0; i++)
        {
            var card = Owner.RunState.Rng.CombatCardSelection.NextItem(candidates);
            if (card is null) break;
            candidates.Remove(card);
            if (card.Pile?.Type == PileType.Discard) await CardCmd.Exhaust(context, card);
        }
    }

    protected override void OnUpgrade()
    {
        EnergyCost.UpgradeBy(-1);
    }
}
