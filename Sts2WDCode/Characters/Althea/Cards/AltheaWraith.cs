using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Models;

namespace Sts2WD.Sts2WDCode.Characters.Althea;

public sealed class AltheaWraith() : AltheaCard(AltheaCardKind.Wraith)
{
    private int _pendingEtherealDraws;
    private int _pendingDrawTurn = -1;

    public override async Task AfterCardExhausted(PlayerChoiceContext context, CardModel card, bool causedByEthereal)
    {
        if (card != this) return;
        if (!causedByEthereal)
        {
            await CardPileCmd.Draw(context, 1, Owner);
            return;
        }
        int turn = Owner.PlayerCombatState!.TurnNumber;
        if (_pendingDrawTurn != turn) _pendingEtherealDraws = 0;
        _pendingDrawTurn = turn;
        _pendingEtherealDraws++;
    }

    public override async Task AfterFlush(PlayerChoiceContext context, Player player,
        IReadOnlyCollection<CardModel> flushedCards, IReadOnlyCollection<CardModel> retainedCards)
    {
        if (player != Owner || _pendingEtherealDraws == 0) return;
        int count = _pendingDrawTurn == player.PlayerCombatState?.TurnNumber ? _pendingEtherealDraws : 0;
        _pendingEtherealDraws = 0;
        _pendingDrawTurn = -1;
        if (count > 0) await CardPileCmd.Draw(context, count, player);
    }

    protected override void DeepCloneFields()
    {
        base.DeepCloneFields();
        // A copy has not itself exhausted, so it cannot inherit a queued draw.
        _pendingEtherealDraws = 0;
        _pendingDrawTurn = -1;
    }
}
