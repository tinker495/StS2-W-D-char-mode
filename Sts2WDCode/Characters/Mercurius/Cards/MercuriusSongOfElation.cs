using HarmonyLib;
using System.Runtime.CompilerServices;
using MegaCrit.Sts2.Core.Combat;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Localization.DynamicVars;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Entities.Players;

namespace Sts2WD.Sts2WDCode.Characters.Mercurius;

public sealed class MercuriusSongOfElation() : MercuriusSongCard(CardRarity.Common)
{
    protected override IEnumerable<DynamicVar> CanonicalVars => [new CardsVar(1)];

    protected override Task WhenDrawn(PlayerChoiceContext context)
    {
        int count = DynamicVars.Cards.IntValue;
        if (!DrawCompletionPatch.Defer(this, count)) UpgradeHand(count);
        return Task.CompletedTask;
    }

    private void UpgradeHand(int count)
    {
        if (CombatManager.Instance.IsOverOrEnding || Owner.PlayerCombatState is not { } combat) return;
        var eligible = combat.Hand.Cards.Where(card => card != this && card.IsUpgradable).ToList();
        foreach (var card in MegaCrit.Sts2.Core.Extensions.IEnumerableExtensions.TakeRandom(eligible, count, Owner.RunState.Rng.CombatCardSelection))
            CardCmd.Upgrade(card);
    }
    protected override void OnUpgrade() { DynamicVars.Cards.UpgradeValueBy(1m); }

    // v0.111.1 has per-card draw hooks but no hook after a complete Draw batch.
    // Only this song delays its effect; native drawing and other songs finish first.
    [HarmonyPatch(typeof(CardPileCmd), nameof(CardPileCmd.Draw),
        [typeof(PlayerChoiceContext), typeof(decimal), typeof(Player), typeof(bool)])]
    private static class DrawCompletionPatch
    {
        private sealed class DrawBatch
        {
            public int Depth;
            public List<(MercuriusSongOfElation Song, int Count)> Effects { get; } = [];
        }

        private static readonly ConditionalWeakTable<Player, DrawBatch> Active = new();

        public static bool Defer(MercuriusSongOfElation song, int count)
        {
            if (!Active.TryGetValue(song.Owner, out var batch)) return false;
            batch.Effects.Add((song, count));
            return true;
        }

        private static void Prefix(Player player, out DrawBatch __state)
        {
            __state = Active.GetValue(player, static _ => new DrawBatch());
            __state.Depth++;
        }

        private static void Postfix(ref Task<IEnumerable<CardModel>> __result, Player player, DrawBatch __state) =>
            __result = FinishDraw(__result, player, __state);

        private static async Task<IEnumerable<CardModel>> FinishDraw(Task<IEnumerable<CardModel>> draw, Player player, DrawBatch batch)
        {
            IEnumerable<CardModel> drawn;
            try { drawn = await draw; }
            catch
            {
                batch.Effects.Clear();
                throw;
            }
            finally
            {
                if (--batch.Depth == 0) Active.Remove(player);
            }
            // Soul Song can draw this card inside another Draw. Wait for that
            // player's outer draw too, and retain the strength at trigger time.
            if (batch.Depth == 0)
                foreach (var (song, count) in batch.Effects) song.UpgradeHand(count);
            return drawn;
        }
    }
}
