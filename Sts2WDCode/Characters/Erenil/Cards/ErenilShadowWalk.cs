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

public sealed class ErenilShadowWalk() : ErenilCard(1, CardType.Skill, CardRarity.Common, TargetType.AnyEnemy)
{
    protected override IEnumerable<DynamicVar> CanonicalVars => [new BlockVar(7m, ValueProp.Move)];
    public override bool GainsBlock => true;
    protected override IEnumerable<IHoverTip> ExtraHoverTips => base.ExtraHoverTips.Concat([HoverTipFactory.FromPower<BlockNextTurnPower>()]);

    protected override async Task Play(PlayerChoiceContext context, CardPlay play, bool empowered)
    {
        ArgumentNullException.ThrowIfNull(play.Target);
        if (CombatState is not { } combat) return;
        if (ErenilShadowCommand.IsAttacking(play.Target))
            await CreatureCmd.GainBlock(Owner.Creature, DynamicVars.Block, play);
        else
        {
            decimal amount = Hook.ModifyBlock(combat, Owner.Creature, DynamicVars.Block.BaseValue, ValueProp.Move, this, play, out _);
            await PowerCmd.Apply<BlockNextTurnPower>(context, Owner.Creature, amount, Owner.Creature, this);
        }
    }

    protected override void OnUpgrade()
    {
        DynamicVars.Block.UpgradeValueBy(3m);
    }
}
