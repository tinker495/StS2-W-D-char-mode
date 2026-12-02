using System.Reflection;
using BaseLib.Utils;
using HarmonyLib;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Models;

namespace Sts2WD.Sts2WDCode.Characters.Mercurius;

internal static class MercuriusReenactedCard
{
    private static readonly SavedSpireField<CardModel, bool> PermanentEthereal =
        new(() => false, "Sts2WD_MercuriusReenactedEthereal");

    public static void Initialize() => PermanentEthereal.CopyOnClone();

    public static void MakePermanent(CardModel card)
    {
        card.AssertMutable();
        PermanentEthereal.Set(card, true);
        Restore(card);
    }

    private static void Restore(CardModel card)
    {
        if (PermanentEthereal.Get(card) && !card.GetKeywordsWithSources(KeywordSources.Local).Contains(CardKeyword.Ethereal))
            card.AddKeyword(CardKeyword.Ethereal);
    }

    // Native v0.111.1 saves properties, not instance-added keywords. BaseLib
    // persists the marker; restore only marked cards after native reconstruction.
    [HarmonyPatch(typeof(CardModel), nameof(CardModel.FromSerializable))]
    private static class LoadPatch
    {
        private static void Postfix(CardModel __result) => Restore(__result);
    }

    [HarmonyPatch]
    private static class UpgradePatch
    {
        private static IEnumerable<MethodBase> TargetMethods()
        {
            yield return AccessTools.Method(typeof(CardModel), nameof(CardModel.UpgradeInternal));
            yield return AccessTools.Method(typeof(CardModel), nameof(CardModel.DowngradeInternal));
        }

        private static void Postfix(CardModel __instance) => Restore(__instance);
    }
}
