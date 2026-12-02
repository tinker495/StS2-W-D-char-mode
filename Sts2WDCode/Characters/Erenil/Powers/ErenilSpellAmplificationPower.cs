using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.Entities.Powers;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Models.Powers;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public sealed class ErenilSpellAmplificationPower : ErenilPower
{
    private PowerModel? _amplified;
    private decimal _multiplier = 1;
    private List<ITemporaryPower> _temporarySources = [];
    protected override void DeepCloneFields()
    {
        base.DeepCloneFields();
        _amplified = null;
        _temporarySources = [];
    }
    public override Task BeforeCardPlayed(CardPlay play)
    {
        if (play.Card.Owner.Creature == Owner) _temporarySources.Clear();
        return Task.CompletedTask;
    }
    public override async Task BeforePowerAmountChanged(PowerModel power, decimal amount, Creature target, Creature? applier, CardModel? cardSource)
    {
        _amplified = null;
        _multiplier = 1;
        if (applier != Owner || target.Side == Owner.Side || !power.IsVisible || target.HasPower<ArtifactPower>()
            || power.GetTypeForAmount(amount) != PowerType.Debuff
            || _temporarySources.Any(source => source.InternallyAppliedPower.GetType() == power.GetType())) return;
        decimal multiplier = 1;
        for (int i = 0; i < Amount; i++)
        {
            if (!await ErenilResources.SpendMana(new ThrowingPlayerChoiceContext(), Owner.Player!, cardSource)) break;
            multiplier *= 2;
        }
        if (multiplier == 1) return;
        _amplified = power;
        _multiplier = multiplier;
        if (power is ITemporaryPower temporary) _temporarySources.Add(temporary);
    }
    public override decimal ModifyPowerAmountGivenMultiplicative(PowerModel power, Creature giver, decimal amount, Creature? target, CardModel? cardSource) =>
        giver == Owner && power == _amplified && power.GetTypeForAmount(amount) == PowerType.Debuff ? _multiplier : 1;
    public override Task AfterCardPlayed(PlayerChoiceContext context, CardPlay play)
    {
        if (play.Card.Owner.Creature == Owner)
        {
            _amplified = null;
            _temporarySources.Clear();
        }
        return Task.CompletedTask;
    }
}
