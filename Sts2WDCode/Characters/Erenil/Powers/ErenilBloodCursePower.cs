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

public sealed class ErenilBloodCursePower : ErenilPower
{
    public override async Task AfterHpLost(PlayerChoiceContext context, decimal amount)
    {
        foreach (var enemy in Owner.CombatState!.HittableEnemies.ToList())
            await CreatureCmd.Damage(context, enemy, amount * Amount, ValueProp.Unpowered | ValueProp.Unblockable | ValueProp.Move, Owner, null, null);
    }
}
