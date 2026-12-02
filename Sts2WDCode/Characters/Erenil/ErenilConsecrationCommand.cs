using MegaCrit.Sts2.Core.Combat;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Models;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public static class ErenilConsecrationCommand
{
    public static int ConsecrationCount(Player player) => player.Creature.GetPower<ErenilConsecrationPower>()?.Amount ?? 0;
    public static int ConsecrationCountThisTurn(Player player) => player.Creature.GetPower<ErenilConsecrationPower>()?.ThisTurn ?? 0;
    public static void Synchronize(CardModel card, bool notifyUpgrade = false)
    {
        if (card is not ErenilCard { IsConsecrated: true } blessed || card.Owner.PlayerCombatState is null) return;
        int count = ConsecrationCount(card.Owner);
        while (blessed.ConsecrationApplied < count)
        {
            if (notifyUpgrade) CardCmd.Upgrade(blessed);
            else
            {
                blessed.UpgradeInternal();
                blessed.FinalizeUpgradeInternal();
            }
            blessed.ConsecrationApplied++;
        }
    }
    public static async Task Consecrate(PlayerChoiceContext context, Player player)
    {
        if (player.PlayerCombatState is null || CombatManager.Instance.IsOverOrEnding) return;
        await PowerCmd.Apply<ErenilConsecrationPower>(context, player.Creature, 1, player.Creature, null);
        var state = player.Creature.GetPower<ErenilConsecrationPower>();
        if (state is null) return;
        state.ThisTurn++;
        foreach (var card in player.PlayerCombatState.AllCards.ToList()) Synchronize(card, notifyUpgrade: true);
        foreach (var power in player.Creature.Powers.OfType<ErenilPower>().ToList())
            await power.AfterConsecration(context);
    }
}
