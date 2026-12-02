using HarmonyLib;
using System.Reflection;
using MegaCrit.Sts2.Core.Combat;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.Entities.Powers;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Models.Powers;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

// v0.114.0 a7b9a9c0: these callbacks restore stats and remove their wrappers directly,
// bypassing TickDownDuration and its native SkipNextDurationTick extension point.
[HarmonyPatch]
internal static class ErenilTemporaryDebuffExpiryPatch
{
    private static IEnumerable<MethodBase> TargetMethods() =>
    [
        AccessTools.Method(typeof(TemporaryStrengthPower), nameof(TemporaryStrengthPower.AfterSideTurnEnd)),
        AccessTools.Method(typeof(TemporaryDexterityPower), nameof(TemporaryDexterityPower.AfterSideTurnEnd)),
        AccessTools.Method(typeof(TemporaryFocusPower), nameof(TemporaryFocusPower.AfterSideTurnEnd))
    ];

    private static bool Prefix(PowerModel __instance, CombatSide side,
        IEnumerable<Creature> participants, ref Task __result)
    {
        if (__instance.TypeForCurrentAmount != PowerType.Debuff ||
            !__instance.Owner.HasPower<ErenilAggravationPower>() || !participants.Contains(__instance.Owner)) return true;
        __result = Task.CompletedTask;
        return false;
    }
}
