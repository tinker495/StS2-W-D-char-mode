using HarmonyLib;
using MegaCrit.Sts2.Core.Entities.Creatures;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

// v0.114.0 CreatureCmd.Heal calls HealInternal without a cancellable healing hook.
// Scope this compatibility extension to the explicitly required Shadow Rift restriction.
[HarmonyPatch(typeof(Creature), nameof(Creature.HealInternal))]
internal static class ErenilShadowRiftHealing
{
    private static bool Prefix(Creature __instance, decimal amount)
        => amount <= 0m || !__instance.HasPower<ErenilShadowRiftPower>();
}
