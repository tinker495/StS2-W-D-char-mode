using Godot;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Nodes.Cards;

namespace Sts2WD.Sts2WDCode.Characters.Mercurius;

internal static class MercuriusCardAppearance
{
    internal static void ApplyTo(NCard card)
    {
        if (card.Model!.Rarity == CardRarity.Ancient) return;

        // The body already contains blue and gold; pool HSV would recolor both.
        card.GetNode<TextureRect>("%Frame").Material = null;
    }
}
