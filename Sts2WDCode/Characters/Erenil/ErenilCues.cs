using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Models;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

// Shared with the Tone enum in combat_playback.gd.
internal enum ErenilTone { Blood, Shadow, Light }

/// <summary>
/// Which gesture a card asks for. The hand that acts follows the card: the right one cuts,
/// the left one works the blood, and prayers bring both together.
/// </summary>
internal static class ErenilCues
{
    public const string Attack = "Attack";
    public const string Cast = "Cast";
    public const string Flood = "Flood";
    public const string Guard = "Guard";
    public const string Offering = "Offering";
    public const string Focus = "Focus";
    public const string Pray = "Pray";
    public const string PowerUp = "PowerUp";
    public const string Consecrate = "Consecrate";
    public const string Eclipse = "Eclipse";
    public const string SolarWedge = "SolarWedge";

    public static string Gesture(CardModel card) => card switch
    {
        ErenilBloodThorns or ErenilDeathsTouch or ErenilShadowSpear or ErenilShadowStake or ErenilShadowCrush
            or ErenilUnleashedMana or ErenilLifeDrain or ErenilTruebloodMight => Cast,
        ErenilFrigidFreeze or ErenilGravesMiasma or ErenilShadowWave or ErenilShadowRipple
            or ErenilBloodSeaDragon => Flood,
        ErenilRadiance or ErenilSolarWrath or ErenilBanishmentLight => Consecrate,
        ErenilCallTheNight or ErenilLunarEclipse or ErenilSolarEclipse => Eclipse,
        { Type: CardType.Attack } => Attack,

        ErenilSolarWedge => SolarWedge,
        ErenilCursedHound or ErenilShadowTheater or ErenilGravesMight => Eclipse,
        ErenilHolyStar or ErenilZodiac or ErenilCrownOfRadiance or ErenilShieldOfFaith or ErenilFullLight
            or ErenilTrialOfTheSun or ErenilLordOfTheSky or ErenilAsceticism => Consecrate,
        { Type: CardType.Power } => PowerUp,

        ErenilBloodFlow or ErenilLifeTransfer => Offering,
        ErenilCard { IsConsecrated: true } or ErenilFaith or ErenilPrayer or ErenilFasting or ErenilMeditation
            or ErenilRepentance or ErenilConfession or ErenilBlessing or ErenilAlmightyLight => Pray,
        ErenilElementalAbsorption => Focus,
        { GainsBlock: true } => Guard,
        ErenilShadowCurtain => Guard,
        { TargetType: TargetType.Self or TargetType.AnyAlly } => Focus,
        _ => Cast
    };

    public static ErenilTone Tone(CardModel card) => card switch
    {
        ErenilShadowBlade or ErenilShadowImitation or ErenilShadowRift or ErenilShadowSpear or ErenilShadowStake
            or ErenilShadowWave or ErenilShadowRipple or ErenilShadowMonster or ErenilShadowWalk or ErenilShadowCurtain
            or ErenilDeepDarkness or ErenilDarkInsight or ErenilDeathsTouch or ErenilGravesMiasma or ErenilShadowCrush
            or ErenilCursedHound or ErenilShadowTheater or ErenilGravesMight
            or ErenilCallTheNight or ErenilLunarEclipse or ErenilSolarEclipse => ErenilTone.Shadow,
        ErenilTask or ErenilSolarFire or ErenilCard { IsConsecrated: true } => ErenilTone.Light,
        _ => ErenilTone.Blood
    };

    // Every tone has one plain form per gesture. A shape as particular as a breaker, a lance
    // or an eclipse belongs to the cards that are named after it.
    public static bool HasOwnShape(CardModel card) => card is ErenilBloodWave or ErenilShadowSpear
        or ErenilCallTheNight or ErenilLunarEclipse or ErenilSolarEclipse;

    // Clip time at which each gesture lands. Native waits and playback share these.
    public static float Contact(string gesture) => gesture switch
    {
        Attack => .375f,
        Cast => .417f,
        Flood => .42f,
        Consecrate or Eclipse => .45f,
        _ => 0f
    };
}
