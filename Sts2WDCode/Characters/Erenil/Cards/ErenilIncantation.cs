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

public sealed class ErenilIncantation() : ErenilCard(0, CardType.Skill, CardRarity.Common, TargetType.Self)
{
    protected override bool UsesMana => !IsUpgraded;
    protected override IEnumerable<IHoverTip> ExtraHoverTips => base.ExtraHoverTips.Concat([HoverTipFactory.FromKeyword(CardKeyword.Exhaust)]);

    protected override async Task Play(PlayerChoiceContext context, CardPlay play, bool empowered)
    {
        if (!IsUpgraded && !empowered) return;
        await CardPileCmd.AutoPlayFromDrawPile(context, Owner, 1, CardPilePosition.Bottom, forceExhaust: true);
    }
}
