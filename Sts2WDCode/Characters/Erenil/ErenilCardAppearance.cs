using Godot;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Nodes.Cards;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

internal static class ErenilCardAppearance
{
    internal static void ApplyTo(NCard card)
    {
        if (card.Model!.Rarity == CardRarity.Ancient) return;

        // The texture contains all three colors; pool HSV would recolor the ornaments.
        card.GetNode<TextureRect>("%Frame").Material = null;
    }
}
