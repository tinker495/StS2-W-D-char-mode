using MegaCrit.Sts2.Core.Entities.Powers;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Models;
using Sts2WD.Sts2WDCode.Powers;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public abstract class ErenilPower : Sts2WDPower
{
    public override PowerType Type => PowerType.Buff;
    public override PowerStackType StackType => PowerStackType.Counter;
    public virtual Task AfterPrayer(PlayerChoiceContext context, IReadOnlyList<CardModel> generated) => Task.CompletedTask;
    public virtual Task AfterConsecration(PlayerChoiceContext context) => Task.CompletedTask;
    public virtual Task AfterHpLost(PlayerChoiceContext context, decimal amount) => Task.CompletedTask;
    public virtual Task AfterManaGained(PlayerChoiceContext context, decimal amount) => Task.CompletedTask;
}
