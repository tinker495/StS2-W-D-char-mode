using BaseLib.Abstracts;
using MegaCrit.Sts2.Core.Entities.Powers;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Models.Powers;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public abstract class ErenilPower : CustomPowerModel
{
    public override PowerType Type => PowerType.Buff;
    public override PowerStackType StackType => PowerStackType.Counter;
    public override string CustomPackedIconPath => ModelDb.Power<DarkEmbracePower>().PackedIconPath;
    public override string CustomBigIconPath => ModelDb.Power<DarkEmbracePower>().ResolvedBigIconPath;
    public virtual Task AfterPrayer(PlayerChoiceContext context, IReadOnlyList<CardModel> generated) => Task.CompletedTask;
    public virtual Task AfterConsecration(PlayerChoiceContext context) => Task.CompletedTask;
    public virtual Task AfterHpLost(PlayerChoiceContext context, decimal amount) => Task.CompletedTask;
    public virtual Task AfterManaGained(PlayerChoiceContext context, decimal amount) => Task.CompletedTask;
}
