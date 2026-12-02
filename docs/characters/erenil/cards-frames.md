# 에레닐 카드 테두리

## 외형과 적용 범위

검은색에 가까운 검붉은 본체에 네 모서리만 금색 곡선과 흰색 포인트로 장식합니다. 금색 이중 곡선, 작은 흰색 마름모와 끝 장식으로 구성하며, 카드 중앙과 설명 영역은 비워둡니다. 본체의 경사면에는 어두운 붉은색이 드러납니다.

원작 카드의 전체 형태와 투명한 일러스트 창을 유지합니다. 희귀도별 제목 띠와 일러스트 테두리, 유형 명패, 비용 아이콘은 기존 표시를 사용합니다. 위쪽 모서리 장식 일부는 원작 비용 아이콘과 제목 띠 뒤에 놓입니다.

| 항목 | 적용 파일 및 규격 |
|---|---|
| 카드 본체 | `Sts2WD/images/cards/erenil/frame.png`, 598×844 RGBA |
| 텍스처 선택 | `ErenilCardPool.CustomFrame` |
| 본체 색상 유지 | `ErenilCardAppearance`, 기존 `ICardPoolAppearance` 연동 |

일반 공격·스킬·파워와 에레닐 카드 풀의 토큰에 적용합니다. 고대 카드는 원작의 전체 일러스트 전용 프레임을 유지합니다. 게임 설치 이력은 [배포 상태](/docs/deployment-status.md)에서 별도로 관리합니다.

## Native integration reference

The source geometry is StS2 v0.111.1 (`cc1f9462`) `res://images/atlases/ui_atlas.sprites/card/card_frame_skill_s.tres`. Decompress the atlas before copying its declared region at `AtlasTexture.Margin.Position` into the complete 598×844 canvas. The approved native canvas-item shader export retains source alpha, bevels and surface luminance; no crop, stretch or central stripe is used. Pixels with alpha at most 8 are normalized to transparent black for delivery.

The palette interpolates between RGB `(0.024, 0.012, 0.018)` and `(0.24, 0.042, 0.060)` using `smoothstep(0.13, 0.43, luminance)`. Corner ornamentation occupies only the first 92 pixels from each pair of edges, fading after 62 pixels. Gold inset arcs follow the native rounded body at depths 9 and 18 pixels. Small diamonds centered 22 pixels from each edge use a gold bezel and warm-white core `(0.98, 0.98, 0.94)`; white terminal accents sit 12 and 49 pixels from the adjoining edges. Gold `(0.84, 0.61, 0.22)` follows native luminance with a limited 0.75–1.22 multiplier. The delivered PNG is the canonical approved composition.

Native `NCard.Reload` restores the body, `CardModel.FrameMaterial`, rarity banner and portrait border. BaseLib 3.4.8 selects `CustomFrame` but applies the pool HSV material, which cannot preserve the independent burgundy, gold and white hues. The existing shared `CardAppearance` hook dispatches through `ICardPoolAppearance`; `ErenilCardAppearance` clears only `%Frame.Material` for non-Ancient cards. No new Harmony patch is added. Shared pooled-node restoration and native reload retain ownership of all other presentation state.
