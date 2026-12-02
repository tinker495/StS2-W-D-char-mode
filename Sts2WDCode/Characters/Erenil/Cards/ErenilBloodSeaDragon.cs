using MegaCrit.Sts2.Core.CardSelection;
using MegaCrit.Sts2.Core.Combat;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.Entities.Powers;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Hooks;
using MegaCrit.Sts2.Core.HoverTips;
using MegaCrit.Sts2.Core.Localization.DynamicVars;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Models.Powers;
using MegaCrit.Sts2.Core.ValueProps;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public sealed class ErenilBloodSeaDragon() : ErenilCard(2, CardType.Skill, CardRarity.Rare, TargetType.AllEnemies)
{
    protected override IEnumerable<DynamicVar> CanonicalVars => [new DynamicVar("Debuff", 1m)];
    protected override bool UsesMana => true;
    protected override IEnumerable<IHoverTip> ExtraHoverTips => base.ExtraHoverTips.Concat([HoverTipFactory.FromPower<WeakPower>(), HoverTipFactory.FromPower<VulnerablePower>(), HoverTipFactory.FromPower<ErenilAggravationPower>()]);

    protected override async Task Play(PlayerChoiceContext context, CardPlay play, bool empowered)
    {
        if (!empowered || CombatState is not { } combat) return;
        foreach (var enemy in combat.HittableEnemies.ToList())
        {
            await PowerCmd.Apply<WeakPower>(context, enemy, DynamicVars["Debuff"].BaseValue, Owner.Creature, this);
            await PowerCmd.Apply<VulnerablePower>(context, enemy, DynamicVars["Debuff"].BaseValue, Owner.Creature, this);
            await PowerCmd.Apply<ErenilAggravationPower>(context, enemy, 1m, Owner.Creature, this);
        }
    }

    protected override void OnUpgrade()
    {
        EnergyCost.UpgradeBy(-1);
    }
}
