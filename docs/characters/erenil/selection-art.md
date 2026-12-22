# 캐릭터 선택 화면

목록에서는 [전신 원화](base-art.md#외형)와 같은 열다섯에서 열일곱 살 무렵의 소년이 비스듬히 앞을 본다. 공식 캐릭터처럼 머리가 칸을 가득 채우고 금빛 두 눈이 모두 보인다. 잠금 상태에서는 부푼 머리채와 뺨 옆으로 떨어지는 머리 가닥이 윤곽을 만든다.

검은 해에서 뻗은 황금 불길이 핏빛과 자줏빛 소용돌이 속으로 번진다. 공식 선택 화면처럼 넓은 면을 마른 붓으로 칠하고 인물에는 굵고 고르지 않은 윤곽선을 둘렀다. 빛 번짐은 거의 쓰지 않아 흩날리는 머리카락과 붉은 옷이 배경에서 또렷하게 떨어진다. 소년의 오른쪽 귀 뒤로 가는 땋은 머리가 내려온다. [태양의 쐐기](animation-art.md#태양의-쐐기)가 발동해 두 눈은 금빛이다. 오른손으로 쥔 황금 십자 손보호대에서 [빛의 장검](base-art.md#외형)의 넓은 검날이 길게 뻗는다. 맑은 금빛 유리 같은 날 안쪽에 짧은 황금 날이 들여다보이고, 그 너머로 옷 주름과 왼팔의 소매가 비친다. 왼손 위에는 둥글고 묵직한 진홍색 피 구체가 떠 있다. 그 아래에 맺힌 피가 손가락 사이로 흘러내리고, 떨어지는 방울은 검날 뒤를 지나며 유리 너머로 비친다.

숨을 고르며 눈을 두 번 깜빡이는 동안 머리카락과 혈류가 서로 다른 박자로 움직인다. 불길의 테두리와 검날, 목걸이를 차례로 짧은 빛이 스친다. 이름과 설명이 놓이는 왼쪽은 어두운 자줏빛으로 가라앉는다. 출발을 누르면 왼손 위의 피 구체를 중심으로 시야가 닫힌다.

## Delivery and Integration

[`Erenil`](/Sts2WDCode/Characters/Erenil/Erenil.cs) binds `CustomCharacterSelectIconPath` and `CustomCharacterSelectLockedIconPath` to the [portrait](/Sts2WD/images/charui/erenil/char_select.png) and [locked silhouette](/Sts2WD/images/charui/erenil/char_select_locked.png). One shared alpha keeps the two 132 × 195 opaque tiles registered against `#bc4135` and `#434348`.

`CustomCharacterSelectBg` loads [the selection scene](/Sts2WD/scenes/erenil/char_select_bg_erenil.tscn). The [1920 × 1080 painting](/Sts2WD/images/charui/erenil/char_select_bg.png) and [overlay](/Sts2WD/animations/erenil/select/erenil_select_atlas.spjson) share [one crop](/Sts2WD/scenes/erenil/selection_frame.gd). The native `AnimatedBg` extends beyond the viewport, so the scene compensates for its scale and offset in the selection screen’s coordinates. Keeping canvas x = 1816 visible preserves the fingertips on narrow screens. Wide screens retain the crown. The painted thumb stays clear of the moving reflection.

The [1024 × 1024 page](/Sts2WD/animations/erenil/select/erenil_select_atlas.png) supplies [registered regions](/Sts2WD/animations/erenil/select/erenil_select_atlas.spatlas) for the hair, blood, eyelids and reflections. The hair and blood regions are crops of the painting itself, background included, so a repaint must refresh them or the old colours move over the new ones. The pool and the hanging thread share a mesh with fixed vertices at the fingers. Drops separate below the palm and fall behind the glass blade. A registered strip of that blade covers them, opaque at its two edges and thin between them, so they stay visible through the pane. [Selection animation](animation/selection.py) uses [canvas offsets](animation/select_layout.json) for the 7.2 s `animation` loop consumed by `NSpineAutoPlayer`.

`CustomCharacterSelectTransitionPath` loads [eclipse.tres](/Sts2WD/materials/erenil/eclipse.tres). [Its shader](/Sts2WD/materials/erenil/eclipse.gdshader) tracks the same aspect crop to keep the closing rim centered on the blood sphere at (1632, 303). Native `threshold` runs from a clear image at 0 to solid black at 1.
