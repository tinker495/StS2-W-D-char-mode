using MegaCrit.Sts2.Core.CardSelection;
using MegaCrit.Sts2.Core.Combat;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.HoverTips;
using MegaCrit.Sts2.Core.Localization.DynamicVars;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Models.Powers;
using MegaCrit.Sts2.Core.ValueProps;

namespace Sts2WD.Sts2WDCode.Characters.Mercurius;

public sealed class MercuriusWordsOfSouls() : MercuriusCard(1, CardType.Attack, CardRarity.Uncommon, TargetType.AnyEnemy)
{
    private int _pendingReturnTurn = -1;

    protected override IEnumerable<DynamicVar> CanonicalVars => [new DamageVar(10m, ValueProp.Move)];
    public override async Task AfterCardExhausted(PlayerChoiceContext context, CardModel card, bool causedByEthereal)
    {
        if (card.Owner != Owner || !card.Keywords.Contains(CardKeyword.Ethereal) || Pile?.Type != PileType.Discard) return;
        if (causedByEthereal)
        {
            _pendingReturnTurn = Owner.PlayerCombatState!.TurnNumber;
            return;
        }
        await CardPileCmd.Add(this, PileType.Hand);
    }

    public override async Task AfterFlush(PlayerChoiceContext context, Player player,
        IReadOnlyCollection<CardModel> flushedCards, IReadOnlyCollection<CardModel> retainedCards)
    {
        if (player != Owner || _pendingReturnTurn < 0) return;
        bool returnToHand = _pendingReturnTurn == player.PlayerCombatState?.TurnNumber;
        _pendingReturnTurn = -1;
        if (returnToHand && Pile?.Type == PileType.Discard && !CombatManager.Instance.IsOverOrEnding)
            await CardPileCmd.Add(this, PileType.Hand);
    }

    protected override void DeepCloneFields()
    {
        base.DeepCloneFields();
        _pendingReturnTurn = -1;
    }

    protected override async Task OnPlay(PlayerChoiceContext context, CardPlay cardPlay)
    {
        ArgumentNullException.ThrowIfNull(cardPlay.Target);
        await DamageCmd.Attack(DynamicVars.Damage.BaseValue).FromCard(this, cardPlay).Targeting(cardPlay.Target).Execute(context);
    }
    protected override void OnUpgrade() { DynamicVars.Damage.UpgradeValueBy(3m); }
}
