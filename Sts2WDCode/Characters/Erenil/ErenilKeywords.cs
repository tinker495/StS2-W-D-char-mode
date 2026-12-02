using BaseLib.Patches.Content;
using MegaCrit.Sts2.Core.Entities.Cards;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public static class ErenilKeywords
{
    [CustomEnum("ERENIL_CONSECRATE")]
    [KeywordProperties(AutoKeywordPosition.Before)] public static CardKeyword Consecrate;
    [CustomEnum("ERENIL_MANA")] public static CardKeyword Mana;
}
