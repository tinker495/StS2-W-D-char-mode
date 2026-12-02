using System.Runtime.CompilerServices;
using BaseLib.Utils;
using MegaCrit.Sts2.Core.Combat;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Modding;
using MegaCrit.Sts2.Core.ValueProps;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public static class ErenilResources
{
    private sealed class History
    {
        public int ManaGains;
        public bool LostHp;
        public bool LostHpPreviousTurn;
    }
    private static readonly ConditionalWeakTable<PlayerCombatState, History> Histories = new();
    private static History For(Player player) => Histories.GetValue(player.PlayerCombatState!, _ => new History());
    private static bool Active(Player player) => player.PlayerCombatState != null &&
        player.Creature.CombatState != null && !CombatManager.Instance.IsOverOrEnding;

    public static void Initialize() => ModHelper.SubscribeForCombatStateHooks("Sts2WD.Erenil",
        combat => combat.Players.Select(player => player.Character).OfType<Erenil>().Distinct());
    public static decimal Mana(Player player) => player.Creature.GetPower<ErenilManaPower>()?.Amount ?? 0;
    public static int ManaGainCount(Player player) => player.PlayerCombatState == null ? 0 : For(player).ManaGains;
    public static bool LostHpLastTurn(Player player) => player.PlayerCombatState != null && For(player).LostHpPreviousTurn;

    public static async Task GainMana(PlayerChoiceContext context, Player player, decimal amount = 1, CardModel? source = null)
    {
        if (!Active(player) || amount <= 0) return;
        decimal cap = player.Creature.HasPower<ErenilGravePower>() ? 99 : 1;
        decimal gain = Math.Min(decimal.Floor(amount), Math.Max(0, cap - Mana(player)));
        if (gain <= 0) return;
        decimal before = Mana(player);
        await PowerCmd.Apply<ErenilManaPower>(context, player.Creature, gain, player.Creature, source);
        decimal actual = Mana(player) - before;
        if (actual <= 0) return;
        For(player).ManaGains++;
        foreach (var power in player.Creature.Powers.OfType<ErenilPower>().ToArray())
            await power.AfterManaGained(context, actual);
    }

    public static async Task<bool> SpendMana(PlayerChoiceContext context, Player player, CardModel? source = null)
    {
        if (!Active(player) || Mana(player) < 1) return false;
        await PowerCmd.ModifyAmount(context, player.Creature.GetPower<ErenilManaPower>()!, -1, player.Creature, source);
        foreach (var relic in player.Relics.OfType<ErenilSarcabal>()) await relic.AfterManaSpent(context);
        return true;
    }

    public static async Task GainBlood(PlayerChoiceContext context, Player player, decimal amount, CardModel? source = null)
    {
        if (!Active(player) || amount <= 0) return;
        int before = player.Creature.CurrentHp;
        await CreatureCmd.Heal(player.Creature, amount);
        int healed = Math.Max(0, player.Creature.CurrentHp - before);
        if (healed > 0 && Active(player))
            await PowerCmd.Apply<ErenilBloodPower>(context, player.Creature, healed, player.Creature, source);
    }

    public static async Task LoseHp(PlayerChoiceContext context, Player player, decimal amount, CardModel? source = null)
    {
        if (amount > 0) await CreatureCmd.Damage(context, player.Creature, amount,
            ValueProp.Unblockable | ValueProp.Unpowered | ValueProp.Move, player.Creature, source, null);
    }

    internal static void StartTurn(Player player)
    {
        var history = For(player);
        history.LostHpPreviousTurn = history.LostHp;
        history.LostHp = false;
    }

    internal static async Task HpChanged(Creature creature, decimal delta)
    {
        if (delta >= 0 || creature.Player is not { Character: Erenil } player || !Active(player)) return;
        var context = new BlockingPlayerChoiceContext();
        decimal loss = -delta;
        For(player).LostHp = true;
        if (player.GetRelic<ErenilImmortalBlood>() is { } immortal)
        {
            immortal.ShowTrigger();
            await GainMana(context, player);
        }
        else if (player.GetRelic<ErenilSanguineBrand>() is { } brand)
        {
            brand.ShowTrigger();
            await GainMana(context, player);
        }
        foreach (var power in creature.Powers.OfType<ErenilPower>().ToArray())
            await power.AfterHpLost(context, loss);
    }
}
