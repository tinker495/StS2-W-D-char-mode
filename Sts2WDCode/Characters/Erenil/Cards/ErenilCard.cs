using BaseLib.Utils;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.HoverTips;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Models.Cards;
using Sts2WD.Sts2WDCode.Cards;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

[Pool(typeof(ErenilCardPool))]
public abstract class ErenilCard(int cost, CardType type, CardRarity rarity, TargetType target)
    : Sts2WDCard(cost, type, rarity, target)
{
    protected virtual bool UsesMana => false;
    public virtual bool IsConsecrated => false;
    protected virtual IEnumerable<CardKeyword> CardKeywords => [];
    internal int ConsecrationApplied { get; set; }
    public override int MaxUpgradeLevel => IsConsecrated ? int.MaxValue : base.MaxUpgradeLevel;
    public override bool CanBeGeneratedInCombat => Rarity is not (CardRarity.Basic or CardRarity.Token or CardRarity.Ancient);
    public override bool CanBeGeneratedByModifiers => CanBeGeneratedInCombat;
    public sealed override IEnumerable<CardKeyword> CanonicalKeywords => IsConsecrated
        ? CardKeywords.Append(ErenilKeywords.Consecrate) : CardKeywords;
    protected override string FallbackPortraitPath => Type switch
    {
        CardType.Attack => ModelDb.Card<StrikeIronclad>().PortraitPath,
        CardType.Power => ModelDb.Card<Inflame>().PortraitPath,
        _ => ModelDb.Card<DefendIronclad>().PortraitPath
    };
    protected override IEnumerable<IHoverTip> ExtraHoverTips
    {
        get
        {
            if (UsesMana) yield return HoverTipFactory.FromKeyword(ErenilKeywords.Mana);
            if (IsConsecrated) yield return HoverTipFactory.FromKeyword(ErenilKeywords.Consecrate);
        }
    }
    protected sealed override async Task OnPlay(PlayerChoiceContext context, CardPlay play)
    {
        bool empowered = UsesMana && await ErenilResources.SpendMana(context, Owner, this);
        await Play(context, play, empowered);
        if (IsConsecrated) await ErenilConsecrationCommand.Consecrate(context, Owner);
    }
    protected abstract Task Play(PlayerChoiceContext context, CardPlay play, bool empowered);
    public virtual Task AfterPrayer(PlayerChoiceContext context, IReadOnlyList<CardModel> generated) => Task.CompletedTask;
}
