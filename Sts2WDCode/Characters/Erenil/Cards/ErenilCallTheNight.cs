using MegaCrit.Sts2.Core.Combat;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.Entities.Powers;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.HoverTips;
using MegaCrit.Sts2.Core.Localization.DynamicVars;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Models.Powers;
using MegaCrit.Sts2.Core.ValueProps;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public sealed class ErenilCallTheNight() : ErenilCard(2, CardType.Attack, CardRarity.Rare, TargetType.AllEnemies)
{
    protected override IEnumerable<DynamicVar> CanonicalVars => [new DamageVar(15m, ValueProp.Move), new DynamicVar("BonusDamage", 5m)];
    protected override bool UsesMana => true;
    protected override async Task Play(PlayerChoiceContext context, CardPlay play, bool empowered)
    {
        foreach (var enemy in CombatState!.HittableEnemies.ToList())
        {
            int debuffs = enemy.Powers.Count(power => power.TypeForCurrentAmount == PowerType.Debuff && power is not ITemporaryPower);
            decimal damage = DynamicVars.Damage.BaseValue + (empowered ? debuffs * DynamicVars["BonusDamage"].BaseValue : 0m);
            await DamageCmd.Attack(damage).FromCard(this, play).Targeting(enemy).Execute(context);
        }
    }
    protected override void OnUpgrade()
    {
        DynamicVars.Damage.UpgradeValueBy(3m);
        DynamicVars["BonusDamage"].UpgradeValueBy(2m);

    }
}
