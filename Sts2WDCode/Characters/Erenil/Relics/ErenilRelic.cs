using BaseLib.Utils;
using Sts2WD.Sts2WDCode.Relics;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

[Pool(typeof(ErenilRelicPool))]
public abstract class ErenilRelic : Sts2WDRelic
{
    public virtual bool TryRedirectPrayerToHand() => false;
}
