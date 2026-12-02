# Aselige Event Assets

## Applied State

The [approved refined forest painting](event-art.md) is connected to the implemented Ancient. The full Korean title is **정록 용, 아셀리게**; the English title is **Verdant Dragon, Aselige**. Both epithet entries remain empty to prevent duplication.

| Role | Path | Dimensions / wiring |
|---|---|---|
| Canonical visual anchor & event texture | Sts2WD/images/ancients/aselige.png | 1875 x 839, opaque PNG |
| Event scene | Sts2WD/scenes/ancients/aselige.tscn | Keep Aspect Covered; root rect inverse-transformed to full viewport by the scene-owned layout script; overscanned dark forest ColorRect fallback; mouse input ignored |
| Viewport layout | Sts2WD/scenes/ancients/aselige_background.gd | Compensates for native container scale and offset on tree entry and deferred window resize |

Event texture SHA-256: `5C65B906DB8552E604C34EF774D6CA9B0C8BA8B16111194C47C619D2B122F5E8`. See [runtime integration](event-api.md) for model/scene ownership and [deployment status](/docs/deployment-status.md) for observation scope.
