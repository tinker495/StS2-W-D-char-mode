using HarmonyLib;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.RestSite;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Nodes.CommonUi;
using MegaCrit.Sts2.Core.Odds;
using MegaCrit.Sts2.Core.Rooms;
using MegaCrit.Sts2.Core.Runs;

namespace Sts2WD.Sts2WDCode.Ancients.Aselige;

// Native hooks do not expose room-roll replacement or the cards selected by Smith.
// Bridge those command boundaries without changing their
// timing or launching unawaited gameplay tasks.
internal static class AseligeHooks
{
    [HarmonyPatch(typeof(RunManager), nameof(RunManager.GenerateRooms))]
    private static class StartingAncient
    {
        [HarmonyPostfix]
        private static void Postfix(RunManager __instance)
        {
            var run = __instance.DebugOnlyGetState();
            if (run == null || !AseligeRules.ShouldReplaceNeow(0, run.Players.Select(p => p.Character))) return;
            // Native new-run entry points use ActModel.ToMutable; DeepCloneFields creates
            // a fresh RoomSet. Never modify the canonical act or its shared data.
            run.Acts[0].AssertMutable();
            var rooms = (RoomSet)AccessTools.Field(typeof(ActModel), "_rooms").GetValue(run.Acts[0])!;
            rooms.Ancient = ModelDb.Event<Aselige>();
        }
    }

    [HarmonyPatch(typeof(RunManager), "SetStartedWithNeowFlag")]
    private static class IncludeStartingRoom
    {
        [HarmonyPostfix]
        private static void Postfix(RunManager __instance)
        {
            var run = __instance.DebugOnlyGetState();
            if (run != null && AseligeRules.ShouldReplaceNeow(0, run.Players.Select(p => p.Character)))
                run.ExtraFields.StartedWithNeow = true;
        }
    }

    [HarmonyPatch(typeof(UnknownMapPointOdds), nameof(UnknownMapPointOdds.Roll))]
    private static class UnknownRestSite
    {
        [HarmonyPostfix]
        private static void Postfix(IRunState runState, IEnumerable<RoomType> blacklist, ref RoomType __result)
        {
            if (__result is not (RoomType.Event or RoomType.Monster or RoomType.Shop) || blacklist.Contains(RoomType.RestSite)) return;
            foreach (var relic in runState.Players.SelectMany(p => p.Relics).OfType<AseligeRegenerationGrace>())
            {
                var chance = relic.RestChance;
                if (chance <= 0 || (chance < 1 && runState.Rng.Niche.NextFloat() >= chance)) continue;
                __result = RoomType.RestSite;
                return;
            }
        }
    }

    [HarmonyPatch(typeof(SmithRestSiteOption), nameof(SmithRestSiteOption.OnSelect))]
    private static class SmithedCards
    {
        [HarmonyPostfix]
        private static void Postfix(SmithRestSiteOption __instance, ref Task<bool> __result) =>
            __result = Finish(__result, __instance);

        private static async Task<bool> Finish(Task<bool> original, SmithRestSiteOption option)
        {
            bool smithed = await original;
            if (!smithed) return false;
            // AfterRestSiteSmith exposes only the player, so use Smith's own selected cards.
            var selected = (IEnumerable<CardModel>)AccessTools.Field(typeof(SmithRestSiteOption), "_selection").GetValue(option)!;
            foreach (var card in selected.Distinct())
                foreach (var scales in card.Owner.Relics.OfType<AseligeDeepBlueScales>())
                    scales.AfterSmithUpgrade(card);
            return true;
        }
    }
}
