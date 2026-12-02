using HarmonyLib;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Models.Relics;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

// v0.114.0: Orobas owns the native starter-relic replacement flow, but its
// private refinement table contains vanilla starters only.
[HarmonyPatch(typeof(TouchOfOrobas), "get_RefinementUpgrades")]
internal static class ErenilStarterUpgrade
{
    private static void Postfix(Dictionary<ModelId, RelicModel> __result) =>
        __result[ModelDb.Relic<ErenilImmortalBlood>().Id] = ModelDb.Relic<ErenilSanguineBrand>();
}
