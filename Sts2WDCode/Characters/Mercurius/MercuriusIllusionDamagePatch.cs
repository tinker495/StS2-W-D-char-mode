using HarmonyLib;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Hooks;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.ValueProps;

namespace Sts2WD.Sts2WDCode.Characters.Mercurius;

// AttackCommand.Execute awaits this batch once per hit. Native damage
// hooks run per receiver, so they cannot spend one charge after a whole area hit.
[HarmonyPatch(typeof(CreatureCmd), nameof(CreatureCmd.Damage),
    [typeof(PlayerChoiceContext), typeof(IEnumerable<DamageTargetData>), typeof(decimal), typeof(ValueProp),
     typeof(Creature), typeof(CardModel), typeof(CardPlay), typeof(ModifyDamageHookType)])]
internal static class MercuriusIllusionDamagePatch
{
    private static void Prefix(ref IEnumerable<DamageTargetData>? targetData, ValueProp props, Creature? dealer,
        out MercuriusIllusionPower[] __state)
    {
        __state = [];
        if (!props.IsPoweredAttack() || targetData is null) return;
        // Retain the per-target hit effects when materializing a deferred batch.
        if (targetData is not IReadOnlyList<DamageTargetData>) targetData = targetData.ToList();
        var recipients = targetData.Select(data => data.target);
        IEnumerable<Creature> participants = dealer is null ? recipients : recipients.Append(dealer);
        __state = participants.Select(creature => creature.GetPower<MercuriusIllusionPower>())
            .OfType<MercuriusIllusionPower>().Distinct().ToArray();
    }

    private static void Postfix(ref Task<IEnumerable<DamageResult>> __result,
        PlayerChoiceContext choiceContext, Creature? dealer, MercuriusIllusionPower[] __state)
    {
        if (__state.Length > 0) __result = FinishHit(__result, choiceContext, dealer, __state);
    }

    private static async Task<IEnumerable<DamageResult>> FinishHit(Task<IEnumerable<DamageResult>> damage,
        PlayerChoiceContext context, Creature? dealer, MercuriusIllusionPower[] powers)
    {
        var results = (await damage).ToList();
        foreach (var power in powers) await power.AfterAttackHit(context, dealer, results);
        return results;
    }
}
