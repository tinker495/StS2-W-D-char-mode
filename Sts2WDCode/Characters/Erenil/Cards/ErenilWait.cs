using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Hooks;
using MegaCrit.Sts2.Core.HoverTips;
using MegaCrit.Sts2.Core.Localization.DynamicVars;
using MegaCrit.Sts2.Core.Models.Powers;
using MegaCrit.Sts2.Core.ValueProps;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public sealed class ErenilWait() : ErenilCard(2, CardType.Skill, CardRarity.Uncommon, TargetType.AnyEnemy)
{
    public override CardMultiplayerConstraint MultiplayerConstraint => CardMultiplayerConstraint.MultiplayerOnly;
    public override bool GainsBlock => true;
    protected override IEnumerable<DynamicVar> CanonicalVars => [new BlockVar(13m, ValueProp.Move)];
    protected override IEnumerable<IHoverTip> ExtraHoverTips => base.ExtraHoverTips.Append(HoverTipFactory.FromPower<BlockNextTurnPower>());

    protected override async Task Play(PlayerChoiceContext context, CardPlay play, bool empowered)
    {
        ArgumentNullException.ThrowIfNull(play.Target);
        if (CombatState is not { } combat) return;
        bool immediate = ErenilShadowCommand.IsAttacking(play.Target);
        foreach (var player in combat.Players.Where(player => player.Creature.IsAlive))
        {
            if (immediate) await CreatureCmd.GainBlock(player.Creature, DynamicVars.Block, play);
            else
            {
                decimal amount = Hook.ModifyBlock(combat, player.Creature, DynamicVars.Block.BaseValue, ValueProp.Move, this, play, out _);
                await PowerCmd.Apply<BlockNextTurnPower>(context, player.Creature, amount, Owner.Creature, this);
            }
        }
    }

    protected override void OnUpgrade() => DynamicVars.Block.UpgradeValueBy(3m);
}
