using MegaCrit.Sts2.Core.Combat;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.Entities.Powers;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.HoverTips;
using MegaCrit.Sts2.Core.Localization.DynamicVars;
using MegaCrit.Sts2.Core.Localization;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Models.Powers;
using MegaCrit.Sts2.Core.ValueProps;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public sealed class ErenilBurningBlood() : ErenilCard(1, CardType.Attack, CardRarity.Uncommon, TargetType.AllEnemies)
{
    protected override IEnumerable<DynamicVar> CanonicalVars =>
    [
        new CalculationBaseVar(0m),
        new ExtraDamageVar(1m),
        new CalculatedDamageVar(ValueProp.Move).WithMultiplier(static (card, _) =>
            card.Owner.Creature.MaxHp - Math.Max(0m, card.Owner.Creature.CurrentHp - card.DynamicVars["HpLoss"].BaseValue)),
        new DynamicVar("HpLoss", 4m)
    ];

    protected override void AddExtraArgsToDescription(LocString description)
    {
        base.AddExtraArgsToDescription(description);
        description.Add("InCombat", CombatState != null && CombatManager.Instance.IsInProgress);
    }

    protected override async Task Play(PlayerChoiceContext context, CardPlay play, bool empowered)
    {
        await ErenilResources.LoseHp(context, Owner, DynamicVars["HpLoss"].BaseValue, this);
        await DamageCmd.Attack(Owner.Creature.MaxHp - Owner.Creature.CurrentHp).FromCard(this, play).TargetingAllOpponents(CombatState!).Execute(context);
    }
    protected override void OnUpgrade()
    {
        DynamicVars["HpLoss"].UpgradeValueBy(-2m);
    }
}
