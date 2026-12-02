using BaseLib.Utils.Attributes;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Localization.DynamicVars;
using MegaCrit.Sts2.Core.Saves.Runs;
using MegaCrit.Sts2.Core.ValueProps;

namespace Sts2WD.Sts2WDCode.Characters.Mercurius;

// Preserve the ID already issued by Embracing Flute while moving ownership to Mercurius.
[CustomID("STS2WD-ASELIGE_VERDANT_DRAGON_ADVENT")]
public sealed class MercuriusVerdantDragonAdvent() : MercuriusCard(3, CardType.Attack, CardRarity.Ancient, TargetType.AllEnemies)
{
    private int _permanentBonus;
    public override bool GainsBlock => true;
    public override bool CanBeGeneratedInCombat => false;
    public override bool CanBeGeneratedByModifiers => false;
    public override IEnumerable<CardKeyword> CanonicalKeywords => [CardKeyword.Exhaust];
    protected override IEnumerable<DynamicVar> CanonicalVars =>
        [new DamageVar(15m, ValueProp.Move), new BlockVar(15m, ValueProp.Move), new IntVar("Increase", 3m)];

    [SavedProperty]
    public int PermanentBonus
    {
        get => _permanentBonus;
        set
        {
            AssertMutable();
            _permanentBonus = value;
            UpdateStats();
        }
    }

    protected override async Task OnPlay(PlayerChoiceContext context, CardPlay play)
    {
        await DamageCmd.Attack(DynamicVars.Damage.BaseValue).FromCard(this, play)
            .TargetingAllOpponents(Owner.Creature.CombatState!).Execute(context);
        await CreatureCmd.GainBlock(Owner.Creature, DynamicVars.Block, play);
        int increase = DynamicVars["Increase"].IntValue;
        PermanentBonus += increase;
        if (DeckVersion is MercuriusVerdantDragonAdvent deckCard) deckCard.PermanentBonus += increase;
    }

    protected override void OnUpgrade() => EnergyCost.UpgradeBy(-1);
    protected override void AfterDowngraded() => UpdateStats();
    private void UpdateStats()
    {
        DynamicVars.Damage.BaseValue = 15 + PermanentBonus;
        DynamicVars.Block.BaseValue = 15 + PermanentBonus;
    }
}
