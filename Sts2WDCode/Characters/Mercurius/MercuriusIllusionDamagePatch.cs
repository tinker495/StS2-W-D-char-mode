using HarmonyLib;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.ValueProps;

namespace Sts2WD.Sts2WDCode.Characters.Mercurius;

// v0.111.1 AttackCommand.Execute awaits this batch once per hit. Native damage
// hooks run per receiver, so they cannot spend one charge after a whole area hit.
[HarmonyPatch(typeof(CreatureCmd), nameof(CreatureCmd.Damage),
    [typeof(PlayerChoiceContext), typeof(IEnumerable<Creature>), typeof(decimal), typeof(ValueProp),
     typeof(Creature), typeof(CardModel), typeof(CardPlay)])]
internal static class MercuriusIllusionDamagePatch
{
    private static void Prefix(ref IEnumerable<Creature>? targets, ValueProp props, Creature? dealer,
        out MercuriusIllusionPower[] __state)
    {
        __state = [];
        if (!props.IsPoweredAttack() || targets is null) return;
        var recipients = targets.ToList();
        targets = recipients;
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
