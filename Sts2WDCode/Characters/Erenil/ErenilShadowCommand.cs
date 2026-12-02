using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Hooks;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.MonsterMoves.Intents;
using MegaCrit.Sts2.Core.ValueProps;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public static class ErenilShadowCommand
{
    public static bool IsAttacking(Creature target) => target.Monster?.NextMove.Intents.OfType<AttackIntent>().Any() == true;
    public static async Task<CardModel?> Create(PlayerChoiceContext context, Player player, Creature target)
    {
        if (player.Creature.CombatState is not { } combat || target.Monster is not { } monster) return null;
        var attacks = new List<(decimal Damage, int Hits)>();
        foreach (var intent in monster.NextMove.Intents.OfType<AttackIntent>())
        {
            if (intent.DamageCalc is not { } calculate) continue;
            // Intent totals must be calculated for the recipient, not the local client's player.
            decimal damage = Hook.ModifyDamage(player.RunState, combat, player.Creature, target,
                calculate(), ValueProp.Move, null, null, ModifyDamageHookType.All, CardPreviewMode.None, out _);
            attacks.Add((Math.Max(0, (int)damage), Math.Max(0, intent.Repeats)));
        }
        if (attacks.Count == 0) return null;
        var card = combat.CreateCard<ErenilShadowImitation>(player);
        card.Snapshot(attacks);
        await CardPileCmd.AddGeneratedCardToCombat(card, PileType.Hand, player);
        return card;
    }
}
