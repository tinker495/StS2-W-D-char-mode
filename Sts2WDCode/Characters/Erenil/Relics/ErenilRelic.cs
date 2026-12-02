using BaseLib.Utils;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Models.Relics;
using Sts2WD.Sts2WDCode.Relics;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

[Pool(typeof(ErenilRelicPool))]
public abstract class ErenilRelic : Sts2WDRelic
{
    public override string PackedIconPath => ModelDb.Relic<BurningBlood>().PackedIconPath;
    protected override string PackedIconOutlinePath => "res://images/atlases/relic_outline_atlas.sprites/burning_blood.tres";
    protected override string BigIconPath => "res://images/relics/burning_blood.png";
    public virtual bool TryRedirectPrayerToHand() => false;
}
