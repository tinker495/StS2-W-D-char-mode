using HarmonyLib;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Models.Relics;

namespace Sts2WD.Sts2WDCode.Characters.Mercurius;

// ArchaicTooth's fixed native dictionary has no content registration API.
[HarmonyPatch(typeof(ArchaicTooth), "get_TranscendenceUpgrades")]
internal static class MercuriusAncientCardUpgrade
{
    private static void Postfix(Dictionary<ModelId, CardModel> __result)
        => __result[ModelDb.Card<MercuriusIllusoryStandIn>().Id] = ModelDb.Card<MercuriusRevision>();
}
