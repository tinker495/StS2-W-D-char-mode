# 메르쿠리우스 카드 테두리

## 외형

카드 본체는 `#373741` 기반의 어두운 청회색입니다. 굵은 금색 띠 대신 가는 외곽선과 모서리의 짧은 이중선, 아래 중앙의 작은 고서 장식을 사용합니다. 본문을 둘러싼 안쪽 테두리는 `#F0B94B` 금색입니다. 원작 카드 본체의 모서리, 경사면, 표면 질감과 투명한 일러스트 창을 유지합니다.

희귀도를 나타내는 제목 띠와 일러스트 테두리, 카드 유형 명패 및 비용 아이콘은 기존 표시를 유지합니다. 고대 카드는 원작의 전용 전체 일러스트 프레임을 사용합니다.

## 적용 파일

| 항목 | 경로 및 규격 |
|---|---|
| 카드 본체 | `Sts2WD/images/cards/mercurius/frame.png`, 598×844 RGBA |
| 텍스처 선택 | `MercuriusCardPool.CustomFrame` |
| 본체 색상 유지 | `MercuriusCardAppearance`, 기존 `ICardPoolAppearance` 경로 사용 |

공격·스킬·파워 카드 모두 동일한 본체를 사용하며, 카드 설명과 그림의 위치는 변경하지 않습니다. 이 문서는 저장소의 적용 상태를 설명합니다. 실제 게임 설치 이력은 [배포 상태](/docs/deployment-status.md)에 별도로 기록합니다.

## Native integration and reproduction (agent reference)

The source geometry is Slay the Spire 2 v0.111.1 (`cc1f9462`) `res://images/atlases/ui_atlas.sprites/card/card_frame_skill_s.tres`. Decompress its atlas image before copying the declared region into a transparent 598×844 RGBA canvas at `AtlasTexture.Margin.Position`; `AtlasTexture.GetImage()` cannot blit the compressed atlas in this build. Preserve the complete canvas without cropping or stretching.

Bake the palette through a native canvas-item shader, preserving source alpha. Let `v = dot(source.rgb, vec3(0.2126, 0.7152, 0.0722))`. The body is RGB `(55,55,65)/255 * mix(0.90,1.15,smoothstep(0.10,0.45,v))`. Use the native rounded-rectangle signed distance with center `(299,422)`, half-size before radius `(265,388)`, and radius 34. The outer rule lies at depth 5.5 pixels with a 1–2 pixel antialiased half-width. A second rule lies at depth 14 with 0.65–1.5 pixel half-width, confined to corners with a 54–88 pixel fade. Small terminal accents and a book-like mark beneath the text use muted gold `(0.76,0.65,0.42) * clamp(v/0.29,0.80,1.16)`. The rectangular inner rule is centered at `(299,422)` with half-size `(254,364)`, 1.5–3 pixel antialiased half-width, and exact RGB `(240,185,75)/255`. Export the complete 598×844 canvas without cropping; normalize pixels with alpha at most 8 to transparent black. The delivered PNG is the canonical approved composition.

`NCard.Reload` assigns native frame geometry, `CardModel.FrameMaterial` and rarity-dependent `BannerMaterial`. BaseLib 3.4.8 supplies the pool's `CustomFrame` and HSV material. HSV alone cannot preserve separate blue and gold hues, so the existing shared `CardAppearance` reload hook invokes `MercuriusCardAppearance` to clear only `%Frame.Material`. No new Harmony patch is introduced. Ancient cards bypass this treatment. Shared pooled-node restoration and native reload continue to own all other presentation state.
