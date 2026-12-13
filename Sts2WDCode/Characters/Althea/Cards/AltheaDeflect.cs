using MegaCrit.Sts2.Core.Entities.Cards;

namespace Sts2WD.Sts2WDCode.Characters.Althea;

public sealed class AltheaDeflect() : AltheaCard(AltheaCardKind.Deflect)
{
    protected override void OnUpgrade()
    {
        base.OnUpgrade();
        AddKeyword(CardKeyword.Retain);
    }
}
