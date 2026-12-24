# Thử nối khung bằng nhiều ảnh tham chiếu (câu 2)

## Bước 1. Tạo ảnh nhiều góc của Bách
Đính kèm `bach_can_canh.png`, dán prompt dưới, lưu kết quả thành `2_bach_nhieu_goc.png`.

```
Use the attached photo as the only identity source. Create a photorealistic character reference sheet of exactly this man, landscape 16:9, high resolution, six large equal panels in two rows of three, plain light grey background, soft even studio light, no text, no labels, no logo other than the one already on the clothing.
Every panel is head and shoulders, the same person, same age, same face shape, eyes, nose, mouth, skin, hairline, hairstyle, clothing and accessories as the photo. Do not beautify, slim, widen or restyle anything.
Row 1: (1) facing the camera, calm, lips closed. (2) head turned 30 degrees toward the right side of the image, eyes looking that way. (3) head turned 60 degrees toward the right side of the image, eyes looking that way.
Row 2: (4) facing the camera, light natural smile showing a little of the teeth. (5) head turned 30 degrees toward the right side of the image, speaking naturally with the mouth slightly open. (6) head turned 30 degrees toward the opposite side, lips closed.
Eyes open in every panel. The face must fill most of each panel.
```

## Bước 2. Tạo ảnh nhiều góc của Lan
Đính kèm `lan_can_canh.png`, dán prompt dưới, lưu kết quả thành `3_lan_nhieu_goc.png`.

```
Use the attached photo as the only identity source. Create a photorealistic character reference sheet of exactly this woman, landscape 16:9, high resolution, six large equal panels in two rows of three, plain light grey background, soft even studio light, no text, no labels, no logo other than the one already on the clothing.
Every panel is head and shoulders, the same person, same age, same face shape, eyes, nose, mouth, skin, hairline, hairstyle, clothing and accessories as the photo. Do not beautify, slim, widen or restyle anything.
Row 1: (1) facing the camera, calm, lips closed. (2) head turned 30 degrees toward the left side of the image, eyes looking that way. (3) head turned 60 degrees toward the left side of the image, eyes looking that way.
Row 2: (4) facing the camera, warm natural smile showing a little of the teeth. (5) head turned 30 degrees toward the left side of the image, speaking naturally with the mouth slightly open. (6) head turned 30 degrees toward the opposite side, lips closed.
Eyes open in every panel. The face must fill most of each panel.
```

## Bước 3. Tạo câu 2 trong Google Vids
Video AI, chọn thẻ **Tạo** (không phải Tạo ảnh động), bấm **Thành phần**, thêm đủ 3 ảnh (mức tối đa) theo đúng thứ tự:
1. `1_khung_cuoi_cau_1.png`
2. `2_bach_nhieu_goc.png`
3. `3_lan_nhieu_goc.png`

Chọn Omni, khổ ngang, 7 giây, 2 biến thể, rồi dán prompt:

```
OUTPUT CONTRACT: ONE continuous take, landscape 16:9, 1920×1080, 24 fps, full-bleed, no cut, no title, no subtitle.
ATTACHED IMAGES, each with one job:
- Image 1 (1_khung_cuoi_cau_1.png) is the exact FIRST FRAME of this video: same framing, set, light, body position and head angle. Movement continues smoothly from it, no cut, no jump.
- Image 2 (2_bach_nhieu_goc.png) is the identity sheet of Bách, the man on the left.
- Image 3 (3_lan_nhieu_goc.png) is the identity sheet of Lan, the woman on the right.
FACE LOCK (highest priority): whenever a head turns, take the face shape, jaw, cheeks, eyes, nose, mouth, hairline and hairstyle from that person's identity sheet at the matching angle. Do not guess a new face, widen the face or change age. The sheets are for identity only: never show their layout, plain background or a second copy of a person.

FRAMING: the same static eye-level two-shot as Image 1, same distance and angle.
STUDIO / WARDROBE LOCK: exactly as in Image 1. Change no prop, outfit or face.
LEFT: Bách (Image 2): adult Vietnamese man, short neat side-parted black hair, burgundy knit quarter-zip sweater, cream-striped collar, cream shirt, white 'Ngư Quỳnh Foods' chest logo, seated on the left.
RIGHT: Lan (Image 3): adult Vietnamese woman, half-up long dark hair, pearl drop earrings, cream tweed jacket, burgundy trim and collar bow, pearl-gold buttons, burgundy skirt, seated on the right.
SPEAKER LOCK: Bách is the ONLY person who speaks. Lan is the LISTENER: lips stay naturally closed and still for the ENTIRE clip including the last second, no mouthing along, no open-mouth laugh; nghe chăm chú, thỉnh thoảng gật nhẹ, khóe môi hơi cười, miệng KHÉP. Accurate Vietnamese lip-sync on Bách's mouth only.
EYE LINE: Bách looks at Lan, with brief natural glances down at sentence breaks; Lan looks at Bách. Nobody looks into the lens.
CAMERA: natural documentary two-shot at eye level on a locked tripod; hosts relaxed, angled slightly toward each other; no shake, pan, zoom or reframing.
OPENING: start on Image 1, then the line begins within 0.3 second.
ENDING: after the last word both faces turn enough to the camera side to be fully seen, eyes open, lips closed; hold still for the last half second.

SCRIPT LOCK: dialogue verbatim from script entry 1b. Speak exactly once, in full, no paraphrase, no omitted, added, repeated or reordered word.
VERBATIM LINE:
“Mình là Bách, và hôm nay mình rất vui khi tiếp tục được trò chuyện cùng bạn Lan.”

CONVERSATION CONTEXT (for acting only. NEVER speak, show or caption these two lines):
  before: Bách: … chào quý vị và các bạn đã quay trở lại với podcast của Ngư Quỳnh Foods!
  after: Lan: Lan xin chào Bách và chào tất cả các bạn! Bách này, ở tập trước, mình …

NATURAL CONVERSATION & EMOTIONAL DELIVERY: a real conversation between colleagues, NOT a recital.
- Communicative purpose: a clear friendly pivot to a new topic, lifted energy, brighter voice.
- Stressed words (lightly, not shouted): “Bách”, “Lan”.
- Beats (guides, breathe naturally): after “Mình là Bách,” a natural beat of roughly 0.22 s.
- Pace: vừa. Natural speed for the emotion; do not rush. Optional body language, only if it comes naturally: quay sang Lan, mỉm cười.
- EXPRESSION: a living face, not a recital: small nods, natural blinks, voice rising and falling.
- Finish the line, then follow ENDING.

AUDIO / VOICE: exactly ONE adult Vietnamese male voice (Bách), natural Northern Vietnamese accent, spontaneous and warm, NOT a news-anchor tone. Quiet room tone only. No music, echo or other voice.

NEGATIVE: wrong speaker, speaker swap, wrong gender voice, lip movement on the listener, extra people, extra dialogue, repeated words, skipped words, subtitles, captions, generated text, watermark, music, face distortion, altered set, altered clothing, camera shake, abrupt zoom, flicker, frozen-person effect, eye contact with the lens, staring at the camera or viewer at any time.
```
