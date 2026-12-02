using MegaCrit.Sts2.Core.Combat;
using MegaCrit.Sts2.Core.Commands;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.GameActions.Multiplayer;
using MegaCrit.Sts2.Core.HoverTips;
using MegaCrit.Sts2.Core.Models;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public static class ErenilPrayerCommand
{
    public static IEnumerable<IHoverTip> HoverTips => [HoverTipFactory.FromCard<ErenilRadiance>(), HoverTipFactory.FromCard<ErenilDawn>(), HoverTipFactory.FromCard<ErenilSunrise>()];
    public static int PrayerCount(Player player) => player.Creature.GetPower<ErenilPrayerCountPower>()?.Amount ?? 0;
    public static int PrayerCountThisTurn(Player player) => player.Creature.GetPower<ErenilPrayerCountPower>()?.ThisTurn ?? 0;
    public static async Task Pray(PlayerChoiceContext context, Player player)
    {
        if (player.Creature.CombatState is not { } combat || CombatManager.Instance.IsOverOrEnding) return;
        // Unselected previews must not become owned combat cards or trigger upgrade rewards.
        CardModel[] options = [ModelDb.Card<ErenilRadiance>().ToMutable(), ModelDb.Card<ErenilDawn>().ToMutable(), ModelDb.Card<ErenilSunrise>().ToMutable()];
        foreach (var option in options)
        {
            option.Owner = player;
            ErenilConsecrationCommand.Synchronize(option);
        }
        List<CardModel> choices;
        if (player.Creature.HasPower<ErenilZodiacPower>()) choices = options.ToList();
        else
        {
            var chosen = await CardSelectCmd.FromChooseACardScreen(context, options, player);
            if (chosen is null) return;
            choices = [chosen];
        }
        List<CardModel> generated = choices.Select(choice => combat.CreateCard(choice.CanonicalInstance, player)).ToList();
        foreach (var card in generated) ErenilConsecrationCommand.Synchronize(card);
        bool toHand = player.Relics.OfType<ErenilRelic>().Any(relic => relic.TryRedirectPrayerToHand());
        foreach (var card in generated)
        {
            await CardPileCmd.AddGeneratedCardToCombat(card, toHand ? PileType.Hand : PileType.Draw, player);
            if (!toHand && card.Pile?.Type == PileType.Draw)
                await CardPileCmd.Add(card, PileType.Draw, CardPilePosition.Bottom, skipVisuals: true);
        }
        await PowerCmd.Apply<ErenilPrayerCountPower>(context, player.Creature, 1, player.Creature, null);
        if (player.Creature.GetPower<ErenilPrayerCountPower>() is { } state) state.ThisTurn++;
        foreach (var card in player.PlayerCombatState!.AllCards.OfType<ErenilCard>().ToList()) await card.AfterPrayer(context, generated);
        foreach (var power in player.Creature.Powers.OfType<ErenilPower>().ToList()) await power.AfterPrayer(context, generated);
    }
}
