using BaseLib.Abstracts;
using BaseLib.Utils;
using Godot;
using MegaCrit.Sts2.Core.Entities.Ancients;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.Events;
using MegaCrit.Sts2.Core.HoverTips;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Runs;
using Sts2WD.Sts2WDCode.Characters.Mercurius;

namespace Sts2WD.Sts2WDCode.Ancients.Aselige;

public sealed class Aselige : CustomAncientModel
{
    public override string CustomScenePath => MainFile.ResPath + "/scenes/ancients/aselige.tscn";
    public override string CustomMapIconPath => MainFile.ResPath + "/images/ancients/aselige_icon.png";
    public override string CustomMapIconOutlinePath => MainFile.ResPath + "/images/ancients/aselige_icon_outline.png";
    public override string CustomRunHistoryIconPath => CustomMapIconPath;
    public override string CustomRunHistoryIconOutlinePath => CustomMapIconOutlinePath;
    public override Color DialogueColor => new("294536");
    public override bool IsValidForAct(ActModel act) => false;

    // AllPossibleOptions also needs the conditionally offered relics for the
    // compendium/debug picker. Actual rolls use the recipient and first act.
    protected override OptionPools MakeOptionPools => new(MakePool(Enum.GetValues<AseligeGift>().Select(Gift).ToArray()));

    public override IEnumerable<EventOption> AllPossibleOptions => Enum.GetValues<AseligeGift>()
        .Select(gift => this.RelicOptionCompatibility(Gift(gift).ToMutable()));

    protected override IReadOnlyList<EventOption> GenerateInitialOptions()
    {
        var owner = RequireOwner();
        if (AseligeRules.IsBlitz(owner.RunState))
        {
            // EventModel.OptionKey derives the key from the class name and drops BaseLib's STS2WD- prefix.
            return
            [
                new EventOption(
                    this,
                    OnBlitzOptionSelected,
                    L10NLookup($"{Id.Entry}.pages.INITIAL.options.BLITZ.title"),
                    L10NLookup($"{Id.Entry}.pages.INITIAL.options.BLITZ.description"),
                    "BLITZ",
                    Array.Empty<IHoverTip>())
            ];
        }

        if (owner.RunState.Modifiers.Count > 0)
            return GenerateNeowModifiers(owner);

        var pools = AseligeRules.GiftPools(owner.RunState.Acts[0], owner.Character is Mercurius);
        return pools.Select(pool =>
        {
            var roll = Rng.NextInt(pool.Sum(option => option.Weight));
            foreach (var option in pool)
            {
                roll -= option.Weight;
                if (roll < 0) return this.RelicOptionCompatibility(Gift(option.Gift).ToMutable());
            }
            throw new InvalidOperationException("Empty Aselige gift pool.");
        }).ToArray();
    }

    protected override AncientDialogueSet DefineDialogues() => AseligeDialogues.CreateSet();

    private Player RequireOwner() => Owner ?? throw new InvalidOperationException("Aselige options require an owner.");

    private async Task OnBlitzOptionSelected()
    {
        var owner = RequireOwner();
        await AseligeRules.GiveNeowRewards(owner);
        var modifiers = GenerateNeowModifiers(owner);
        if (modifiers.Count > 0)
            SetEventState(InitialDescription, modifiers);
        else
            // Done() would also record the card selection as an Ancient relic choice.
            SetEventFinished(L10NLookup($"{Id.Entry}.pages.BLITZ_DONE.description"));
    }

    private IReadOnlyList<EventOption> GenerateNeowModifiers(Player owner)
    {
        List<EventOption> options = [];
        foreach (var modifier in owner.RunState.Modifiers)
        {
            var neowOption = modifier.GenerateNeowOption(this);
            if (neowOption == null) continue;
            var index = options.Count;
            options.Add(new EventOption(
                this,
                () => OnModifierOptionSelected(neowOption, options, index),
                modifier.NeowOptionTitle,
                modifier.NeowOptionDescription,
                modifier.Id.Entry,
                modifier.HoverTips.ToArray()));
        }
        return options.Count > 0 ? [options[0]] : [];
    }

    private async Task OnModifierOptionSelected(Func<Task> modifierFunc, List<EventOption> options, int index)
    {
        await modifierFunc();
        if (index + 1 < options.Count)
            SetEventState(InitialDescription, [options[index + 1]]);
        else
            SetEventFinished(L10NLookup($"{Id.Entry}.pages.DONE.description"));
    }

    private static RelicModel Gift(AseligeGift gift) => gift switch
    {
        AseligeGift.RegenerationGrace => ModelDb.Relic<AseligeRegenerationGrace>(),
        AseligeGift.DeepBreath => ModelDb.Relic<AseligeDeepBreath>(),
        AseligeGift.HarmoniousBlessing => ModelDb.Relic<AseligeHarmoniousBlessing>(),
        AseligeGift.LifeSource => ModelDb.Relic<AseligeLifeSource>(),
        AseligeGift.DragonFlute => ModelDb.Relic<AseligeEmbracingFlute>(),
        AseligeGift.ShiningFilm => ModelDb.Relic<AseligeShiningFilm>(),
        AseligeGift.PurifyingBreath => ModelDb.Relic<AseligePurifyingBreath>(),
        AseligeGift.DeepBlueScales => ModelDb.Relic<AseligeDeepBlueScales>(),
        AseligeGift.CleanPebble => ModelDb.Relic<AseligeCleanPebble>(),
        AseligeGift.SmallSprout => ModelDb.Relic<AseligeSmallSprout>(),
        AseligeGift.LargeSapling => ModelDb.Relic<AseligeLargeSapling>(),
        AseligeGift.PrettyStarfish => ModelDb.Relic<AseligePrettyStarfish>(),
        AseligeGift.NeatlyArrangedSalt => ModelDb.Relic<AseligeNeatlyArrangedSalt>(),
        AseligeGift.GrowingBlessing => ModelDb.Relic<AseligeGrowingBlessing>(),
        _ => throw new ArgumentOutOfRangeException(nameof(gift))
    };
}
