using MegaCrit.Sts2.Core.Combat;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.Entities.Powers;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.HoverTips;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Models.Powers;
using MegaCrit.Sts2.Core.ValueProps;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public sealed class ErenilCursedHoundPower : ErenilPower
{
    public override async Task AfterPowerAmountChanged(PlayerChoiceContext context, PowerModel power, decimal amount, Creature? applier, CardModel? cardSource)
    {
        if (applier != Owner || power.Owner.Side != CombatSide.Enemy || amount == 0 || power is ITemporaryPower || power.GetTypeForAmount(amount) != PowerType.Debuff) return;
        var enemies = Owner.CombatState!.HittableEnemies.ToList();
        if (enemies.Count == 0) return;
        var target = enemies[Owner.Player!.RunState.Rng.CombatTargets.NextInt(enemies.Count)];
        await CreatureCmd.Damage(context, target, Amount, ValueProp.Unpowered, Owner, null, null);
    }
}
