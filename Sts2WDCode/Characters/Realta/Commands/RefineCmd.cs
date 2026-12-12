using MegaCrit.Sts2.Core.CardSelection;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Models.Enchantments;

namespace Sts2WD.Sts2WDCode.Characters.Realta;

public static class RefineCmd
{
    private static int _internalUpgradeDepth;

    public static async Task Refine(PlayerChoiceContext choiceContext, Player player, int amount, AbstractModel source)
    {
        CardSelectorPrefs prefs = new(CardSelectorPrefs.EnchantSelectionPrompt, 1);
        CardModel? card = (await CardSelectCmd.FromHand(choiceContext, player, prefs, CanRefine, source)).FirstOrDefault();
        if (card == null) return;

        await Refine(choiceContext, card, amount);
    }

    public static async Task Refine(PlayerChoiceContext choiceContext, IEnumerable<CardModel> cards, int amount)
    {
        foreach (CardModel card in cards)
            await Refine(choiceContext, card, amount);
    }

    public static async Task Refine(PlayerChoiceContext choiceContext, CardModel card, int amount)
    {
        if (!CanRefine(card)) return;

        int finalAmount = amount + (card.Owner?.Creature.GetPowerAmount<RealtaGoibniusForgingPower>() ?? 0);
        await ApplyRefine(choiceContext, card, finalAmount);
    }

    public static int GetAmount(CardModel card)
    {
        IEnumerable<EnchantmentModel> enchantments = card.Enchantment switch
        {
            RealtaCompositeEnchantment composite => composite.Children,
            { } enchantment => [enchantment],
            _ => []
        };
        Type type = EnchantmentFor(card).GetType();
        return enchantments.Where(enchantment => enchantment.GetType() == type).Sum(enchantment => enchantment.Amount);
    }

    public static void RefinePermanent(CardModel card, int amount)
    {
        if (!CanRefine(card)) return;
        CardCmd.Enchant(EnchantmentFor(card).ToMutable(), card, amount);
        if (amount > 0) RealtaCardAudio.Enchant(card);
        CardCmd.Preview(card);
    }

    public static async Task Upgrade(PlayerChoiceContext choiceContext, IEnumerable<CardModel> cards)
    {
        foreach (CardModel card in cards)
            await Upgrade(choiceContext, card);
    }

    public static Task Upgrade(PlayerChoiceContext choiceContext, CardModel card) =>
        Upgrade(choiceContext, card, true);

    private static async Task Upgrade(PlayerChoiceContext choiceContext, CardModel card, bool propagateMotes)
    {
        if (!card.IsUpgradable) return;
        int previousLevel = card.CurrentUpgradeLevel;
        _internalUpgradeDepth++;
        try
        {
            CardCmd.Upgrade(card);
        }
        finally
        {
            _internalUpgradeDepth--;
        }
        if (card.CurrentUpgradeLevel > previousLevel)
            await OnCombatCardUpgraded(choiceContext, card, propagateMotes);
    }

    internal static bool IsInternalUpgrade => _internalUpgradeDepth > 0;

    internal static async Task OnCombatCardUpgraded(PlayerChoiceContext choiceContext, CardModel card, bool propagateMotes = true)
    {
        if (card.Owner?.Creature is not { } owner) return;
        RealtaCardAudio.Upgrade(card);
        // Snapshot before other triggers move cards; mirrored improvements do not start another cascade.
        var motes = propagateMotes && card.Owner.PlayerCombatState is { } state
            ? state.Hand.Cards.OfType<RealtaMoteOfFlame>().Where(mote => mote != card).ToList()
            : [];
        owner.GetPower<RealtaFaerieArtisanPower>()?.OnCardImproved(card);
        // External CardCmd.Upgrade is synchronous: grant energy before Workshop's power-application animation yields.
        if (owner.GetPower<RealtaHerosSilhouettePower>() is { } silhouette)
            await silhouette.OnCardUpgraded();
        if (owner.GetPower<RealtaOldWorkshopPower>() is { } workshop)
            await workshop.OnCardImproved(choiceContext);
        foreach (var mote in motes)
            await Upgrade(choiceContext, mote, false);
    }

    private static async Task ApplyRefine(PlayerChoiceContext choiceContext, CardModel card, int amount, bool propagateMotes = true)
    {
        if (amount <= 0) return;
        RealtaEnchantments.EnchantTemporarily(card, EnchantmentFor(card), amount);
        await OnCardRefined(choiceContext, card, amount, propagateMotes);
    }

    // Generated-card previews already carry the exact enchantment; only the chosen card publishes the improvement.
    internal static async Task OnCardRefined(PlayerChoiceContext choiceContext, CardModel card, int amount, bool propagateMotes = true)
    {
        if (amount <= 0) return;
        if (card.Owner?.Creature is not { } owner) return;
        var motes = propagateMotes && card.Owner.PlayerCombatState is { } state
            ? state.Hand.Cards.OfType<RealtaMoteOfFlame>().Where(mote => mote != card && CanRefine(mote)).ToList()
            : [];

        owner.GetPower<RealtaFaerieArtisanPower>()?.OnCardImproved(card);
        if (owner.GetPower<RealtaOldWorkshopPower>() is { } workshop)
            await workshop.OnCardImproved(choiceContext);
        if (owner.GetPower<RealtaHerosArmorPower>() is { } armor)
            await armor.OnCardRefined(amount);
        if (owner.GetPower<RealtaPrimalFormPower>() is { } primal)
            await primal.OnCardRefined(amount);
        if (owner.GetPower<RealtaHerosSilhouettePower>() is { } silhouette)
            await silhouette.OnCardRefined(choiceContext);

        foreach (var mote in motes)
            if (CanRefine(mote)) await ApplyRefine(choiceContext, mote, amount, false);
    }

    internal static EnchantmentModel EnchantmentFor(CardModel card) =>
        card.Type == CardType.Attack ? ModelDb.Enchantment<Sharp>() : ModelDb.Enchantment<Adroit>();

    public static bool CanRefine(CardModel card) => EnchantmentFor(card).CanEnchant(card);
}
