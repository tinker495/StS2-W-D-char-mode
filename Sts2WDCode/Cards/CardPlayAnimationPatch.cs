using HarmonyLib;
using MegaCrit.Sts2.Core.Combat;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Hooks;

namespace Sts2WD.Sts2WDCode.Cards;

[HarmonyPatch(typeof(Hook), nameof(Hook.BeforeCardPlayed))]
internal static class CardPlayAnimationPatch
{
    private static void Postfix(CardPlay cardPlay)
    {
        if (CombatManager.Instance.IsOverOrEnding || cardPlay.Player?.Creature is not { IsAlive: true } creature)
            return;

        if (cardPlay.Card is Sts2WDCard { CustomPlayAnimTrigger: { Length: > 0 } trigger })
            creature.GetCreatureNode()?.SetAnimationTrigger(trigger);
    }
}
