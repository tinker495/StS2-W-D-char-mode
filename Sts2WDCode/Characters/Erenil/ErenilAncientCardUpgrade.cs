using HarmonyLib;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Models.Relics;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

// Native v0.114.0 ArchaicTooth owns the replacement selection and upgrade flow.
// Its fixed mapping has no content registration API; add only Erenil's pair.
[HarmonyPatch(typeof(ArchaicTooth), "get_TranscendenceUpgrades")]
internal static class ErenilAncientCardUpgrade
{
    private static void Postfix(Dictionary<ModelId, CardModel> __result)
        => __result[ModelDb.Card<ErenilRitualDagger>().Id] = ModelDb.Card<ErenilLesNaGrein>();
}
