using BaseLib.Abstracts;
using MegaCrit.Sts2.Core.Combat;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using BaseLib.Utils.NodeFactories;
using Sts2WD.Sts2WDCode.Extensions;
using Godot;
using MegaCrit.Sts2.Core.Entities.Characters;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Models.Cards;
using MegaCrit.Sts2.Core.Models.Relics;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public class Erenil : PlaceholderCharacterModel
{
    public const string CharacterId = "Erenil";

    public static readonly Color Color = new("9b72cf");

    public override Color NameColor => Color;
    public override CharacterGender Gender => CharacterGender.Neutral;
    public override int StartingHp => 66;

    public override IEnumerable<CardModel> StartingDeck => [
        ModelDb.Card<ErenilStrike>(), ModelDb.Card<ErenilStrike>(),
        ModelDb.Card<ErenilStrike>(), ModelDb.Card<ErenilStrike>(),
        ModelDb.Card<ErenilDefend>(), ModelDb.Card<ErenilDefend>(),
        ModelDb.Card<ErenilDefend>(), ModelDb.Card<ErenilDefend>(),
        ModelDb.Card<ErenilRitualDagger>(), ModelDb.Card<ErenilFrostbite>()
    ];

    public override IReadOnlyList<RelicModel> StartingRelics => [ModelDb.Relic<ErenilImmortalBlood>()];

    public override Task AfterCurrentHpChanged(Creature creature, decimal delta) => ErenilResources.HpChanged(creature, delta);
    public override Task BeforeSideTurnStart(PlayerChoiceContext context, CombatSide side,
        IReadOnlyList<Creature> participants, ICombatState combatState)
    {
        foreach (var creature in participants)
            if (creature.Player is { Character: Erenil } player) ErenilResources.StartTurn(player);
        return Task.CompletedTask;
    }

    public override CardPoolModel CardPool => ModelDb.CardPool<ErenilCardPool>();
    public override RelicPoolModel RelicPool => ModelDb.RelicPool<ErenilRelicPool>();
    public override PotionPoolModel PotionPool => ModelDb.PotionPool<ErenilPotionPool>();

    public override Control CustomIcon
    {
        get
        {
            var icon = NodeFactory<Control>.CreateFromResource(CustomIconTexturePath);
            icon.SetAnchorsAndOffsetsPreset(Control.LayoutPreset.FullRect);
            return icon;
        }
    }
    public override string CustomRestSiteAnimPath => "res://Sts2WD/scenes/erenil/rest_site.tscn";
    public override string CustomIconTexturePath => "erenil/character_icon.png".CharacterUiPath();
    public override string CustomCharacterSelectIconPath => "erenil/char_select.png".CharacterUiPath();
    public override string CustomCharacterSelectLockedIconPath => "erenil/char_select_locked.png".CharacterUiPath();
    public override string CustomMapMarkerPath => "erenil/map_marker.png".CharacterUiPath();
}
