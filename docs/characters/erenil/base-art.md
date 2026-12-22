# 에레닐의 전신 원화

## 외형

에레닐은 열다섯에서 열일곱 살 무렵으로 보이는 마른 소년이다. [첫 번째 참고 그림](refs/ref1.png)의 차분한 눈매와 부드러운 볼선, 짧은 턱을 [전신 원화](base.png)에 담았다. 키는 머리 길이의 약 5.7배다. 오른쪽 귀 뒤로 가는 땋은 머리가 내려온다. 좁은 어깨를 품이 넉넉한 벽돌빛 튜닉이 감싼다.

얼굴과 목, 손은 연한 복숭아색이 도는 밝은 상아빛이다. 귀 안쪽과 턱 아래, 손가락 마디에는 차분한 장밋빛 그늘이 진다.

상점과 휴식처, 지도에서 보이는 눈동자는 검다. 전투에서는 눈에 진홍빛이 어리고 황금 단검을 쥔 뒤에도 붉은 기가 남는다. 태양의 쐐기가 발동해 장검이 빛을 내는 동안만 두 눈이 금빛으로 빛난다. [선택 화면](selection-art.md)에는 이 순간을 그렸다.

[두 번째 참고 그림](refs/ref2.png)처럼 왼손 위에 피를 띄워 주문을 짓는다. 진홍색 피는 둥글고 묵직한 구체로 뭉친다. 윗면에 짧게 빛이 비치고 검붉은 아랫면에만 방울이 맺힌다. 가늘게 늘어진 핏줄기가 손가락 사이를 지나 아래로 떨어진다.

오른손의 은빛 단검은 날을 따라 두 줄의 홈이 칼끝까지 휘어 내려간다. 손보호대는 손가락 바깥을 돌아 자루 끝과 연결되는 가느다란 은색 고리다. 굵은 머리카락 다발과 튜닉의 주름, 바지와 장화의 접힌 자리를 두세 단계의 넓은 명암으로 나눴다. 재질에 맞춰 짙게 두른 윤곽 덕분에 작은 화면에서도 얼굴과 두 손이 또렷하다.

[변형 1 · 황금 단검](base_variation.png)에서 오른손에 든 무기는 짧고 곧은 양날에 장검의 긴 손잡이와 넓은 십자형 손보호대가 달려 있다. 날부터 둥근 손잡이 끝까지 검 전체가 금으로 만든 듯 보인다.

[변형 2 · 빛의 장검](base_variation_2.png)에서는 손보호대에서 곧게 뻗은 넓은 검날이 짧은 황금 날을 감싼다. 검날은 금빛 유리처럼 맑아 뒤가 은은하게 비친다. 가는 금테와 가운데 능선은 또렷하게 남겨 어떤 배경에서도 검의 모양이 읽힌다. 빛이 시작되는 부분은 더 투명해 그 안의 단검이 그대로 보인다.

## Delivery and Integration

The [1024 × 1536 RGBA master](base.png) is the complete standalone painting. Its crown, chin and soles define the proportions for both variants and the [standing rig](animation-art.md#delivery-and-integration). The red-eyed face comes from this painting. The [combat atlas](/Sts2WD/animations/erenil/combat/erenil_skeleton.spatlas) separates the hand from the round pool of blood. The pool keeps its weight above the palm while [two alternating sources](/Sts2WD/scenes/erenil/blood_magic.gd) feed the fingertips. Each hanging drop narrows to a thread before it breaks free.

The [silver dagger](base.png), [gold dagger](base_variation.png) and [illuminated hilt](base_variation_2.png) guide the `silver`, `auric` and `lit` regions of a single `weapon` slot. The 1536 × 1536 painting leaves space on the left for the full blade. Its guard and point register that blade in the standing rig. The separate `sunlight` region lets [Solar Wedge](animation-api.md#solar-wedge) extend the blade from the crossguard while preserving the hilt.

In [the rig](animation/rig.py), the weapon normally draws between `hand_r` and `fingers_r`. The [turn](animation-api.md#hand-poses-and-attacks) carries the hilt behind the wrist. The palm meets the cuff at (280, 747). The action rotates `carry` and the transformation rotates its child `grip` around (277, 799), in the original canvas coordinates. The complete handle and the continuous thumb and finger contours preserve the grip through a change of pose. The cuff belongs solely to the forearm. The merchant’s two bare hands use separate sleeves and forearms so the right index finger can follow the chin while the left wrist rests at the belt.
