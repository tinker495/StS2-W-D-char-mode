using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Localization;
using MegaCrit.Sts2.Core.Localization.DynamicVars;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.ValueProps;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public sealed class ErenilShadowImitation() : ErenilCard(1, CardType.Attack, CardRarity.Token, TargetType.AnyEnemy)
{
    private List<(decimal Damage, int Hits)> _attacks = [];
    private string? _intentPreview;
    protected override IEnumerable<CardKeyword> CardKeywords => [CardKeyword.Ethereal];
    protected override IEnumerable<DynamicVar> CanonicalVars => [new ErenilShadowDamageVar(), new RepeatVar(0)];
    internal void Snapshot(IEnumerable<(decimal Damage, int Hits)> attacks)
    {
        _attacks = attacks.ToList();
        _intentPreview = null;
        DynamicVars.Damage.BaseValue = _attacks.FirstOrDefault().Damage;
        DynamicVars.Repeat.BaseValue = _attacks.Sum(attack => attack.Hits);
    }
    protected override void DeepCloneFields()
    {
        base.DeepCloneFields();
        _attacks = _attacks.ToList();
        _intentPreview = null;
    }
    internal void UpdateIntentPreview(CardPreviewMode mode, Creature? target, bool runGlobalHooks)
    {
        _intentPreview = string.Join(" / ", _attacks.Select(attack =>
        {
            var damage = new DamageVar(attack.Damage, ValueProp.Move);
            damage.SetOwner(this);
            damage.UpdateCardPreview(this, mode, target, runGlobalHooks);
            var text = new LocString("cards", "STS2WD-ERENIL_SHADOW_IMITATION.intentDamage");
            text.Add(damage);
            text.Add("Hits", attack.Hits);
            return text.GetFormattedText();
        }));
    }
    protected override void AddExtraArgsToDescription(LocString description)
    {
        base.AddExtraArgsToDescription(description);
        description.Add("HasIntent", _attacks.Count > 0);
        description.Add("IntentDamage", _intentPreview ?? string.Join(" / ", _attacks.Select(attack => $"{attack.Damage} × {attack.Hits}")));
    }
    protected override async Task Play(PlayerChoiceContext context, CardPlay play, bool empowered)
    {
        foreach (var attack in _attacks)
        {
            if (play.Target is null || !play.Target.IsAlive) break;
            await DamageCmd.Attack(attack.Damage).FromCard(this, play).Targeting(play.Target).WithHitCount(attack.Hits).Execute(context);
        }
    }
    protected override void OnUpgrade() => EnergyCost.UpgradeBy(-1);
}
