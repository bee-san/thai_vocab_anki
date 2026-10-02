# Spot-check: 50 notes reviewed by hand

Checked 2 October 2026 against the built notes (`build/notes.json`). Reproduce the sample with `python scripts/spot_check_sample.py --seed 20261002 --n 50`. Each note was checked for: meaning, example naturalness and sense, translation, segmentation, romanisation, per-syllable tone and consonant class, classifier, note text, and audio label/source (synthetic voice gender against the sentence's speaker markers; human clips against the exact text).

This is a review by the builder with good Thai knowledge, not a native-speaker proofread. Native review remains pending (see [VALIDATION.md](VALIDATION.md)).

## Sample (seed 20261002)

28 อร่อย · 33 ไหน · 106 รอ · 155 เร็ว · 171 ทั้ง · 192 ใต้ · 225 ดำ · 235 ชิม · 263 ที่สุด · 290 เชื่อ · 294 ทำให้ · 330 ล้าง · 427 แก่ · 439 ยุ่ง · 491 น่ะ · 534 จำเป็น · 547 ยินดี · 558 ห่วง · 586 ชั้น · 649 สู้ · 668 พัก · 691 เลือด · 724 ขวบ · 759 ดึง · 776 ตำแหน่ง · 802 เหตุการณ์ · 832 ประชาชน · 870 ร้าย · 922 ทุเรียน · 930 สุขภาพ · 977 มด · 990 ปีใหม่ · 1006 กว้าง · 1021 ภูมิใจ · 1050 ผู้นำ · 1059 กด · 1109 ได้รับ · 1214 ภาพยนตร์ · 1247 สูญเสีย · 1253 กลายเป็น · 1277 โรงหนัง · 1299 แพะ · 1316 ที่นอน · 1333 จราจร · 1388 ผู้ป่วย · 1396 สดชื่น · 1410 ฝาแฝด · 1425 ฟุตบอล · 1435 ตาราง · 1476 ลำไย

## Results

| Result | Notes |
| --- | --- |
| Pass with no change | 44 |
| Fixed | 3 (ไหน, สู้, ภาพยนตร์: the answer repeated the same note twice) |
| Accepted with a remark | 3 (ใต้, จำเป็น, ที่นอน) |

Every meaning, translation, segmentation, Paiboon/RTGS form, tone and class in the sample was correct. Examples of what was confirmed: อร่อย is read อะ-หร่อย with two low tones (middle-class อ dead; leading ห + ร high class with mai ek); สุขภาพ is read สุก-ขะ-พาบ (low, low, falling); ทุเรียน is high + mid (low-class ท with a short dead syllable → high); ผู้นำ falling + mid; ขวบ low (high-class ข, dead). Synthetic sentences with ผม/ครับ use the male Niwat voice (ดำ, ดึง, กด, ภาพยนตร์, สูญเสีย, แพะ, ที่นอน, จราจร, ตาราง, ลำไย); the others use Premwadee.

### Findings and fixes

| # | Entry | Finding | Fix |
| ---: | --- | --- | --- |
| 33 | ไหน | Notes said the same thing twice ("ไปไหน is also a casual greeting" from the word note and "Also a friendly greeting" from the sentence note) | Removed the sentence note |
| 649 | สู้ | Same duplication ("สู้ๆ keep going!") | Removed the sentence note |
| 1214 | ภาพยนตร์ | Same duplication ("Speech: หนัง. In speech people say หนัง.") | Removed the sentence note |
| 192 | ใต้ | ใต้หนังสือมีอะไร "What's under the book?" puts ใต้ first; มีอะไรอยู่ใต้หนังสือ is more common | Kept: it is Lingopolo's native-recorded sentence and is grammatical |
| 534 | จำเป็น | คุณไม่จำเป็นต้องทำมัน: object มัน is slightly translation-like | Kept: native-recorded Lingopolo sentence, understandable and correct |
| 1316 | ที่นอน | Classifier หลัง not in Wiktionary | Kept: หลัง is the standard classifier for mattresses |

### Systematic follow-up

The duplication found in three notes pointed to a general cause: authors and the human-sentence review often restated the word's note in the sentence note. A scan of all 1,500 entries (word note vs. sentence note: shared quoted glosses, shared Thai phrases, or most English words in common) found 70 such pairs; each was reviewed and the sentence note removed or reduced to the part that is new (for example ติด: "Literally 'cars stuck'"). The fixes are recorded in `scripts/spot_check_fixes_once.py`.

A classifier cross-check against Wiktionary (186 nouns with Wiktionary classifier data) found 7 differences; 5 now list both common forms (ตา ข้าง/ดวง, พัดลม ตัว/เครื่อง, กล้อง ตัว/กล้อง, ไส้กรอก ชิ้น/อัน, เส้นทาง เส้นทาง/เส้น) and 2 keep the everyday classifier (ส้ม ลูก, แกง ถ้วย).

## Independent audit (second sample, seed 4242)

A separate reviewer who did not build the deck checked another 50 random notes (`--seed 4242`) with the same criteria, plus the first 100 words in [WORDS.md](WORDS.md):

9 มา · 50 ขอโทษ · 56 สอง · 59 สี่ · 126 แปด · 246 นั้น · 249 อย่า · 260 จัง · 270 สำหรับ · 291 รู้สึก · 320 น้องชาย · 323 ลูกสาว · 344 เนื้อ · 345 ก๋วยเตี๋ยว · 352 กล้วย · 369 รถไฟ · 379 เดินทาง · 479 ที่#which · 487 น่าจะ · 562 ร้องไห้ · 564 ฝัน · 629 เกือบ · 654 ตัวอย่าง · 658 ชัดเจน · 689 ค่อย · 690 โดยเฉพาะ · 706 ชนิด · 729 กรุณา · 777 พี่น้อง · 800 ทำร้าย · 808 เคารพ · 827 หมู่บ้าน · 852 ผี · 913 น้ำปลา · 961 บุหรี่ · 976 ยุง · 1011 ขี้เกียจ · 1036 ประวัติศาสตร์ · 1056 กัด · 1059 กด · 1167 เหล็ก · 1176 ขณะ · 1232 ห่อ · 1244 ชวน · 1263 เนย · 1289 หิมะ · 1369 บริจาค · 1377 เตะ · 1411 ลูกหลาน · 1471 กิจกรรม

Result: 49 pass, 1 issue. #658 ชัดเจน: the translation "You pronounce Thai very clearly." added "very", which is not in the Thai; corrected to "You pronounce Thai clearly." The reviewer found nothing wrong in positions 1–100. Remarks, not defects: two word clips (รู้สึก, ที่#which) come from Lingopolo entries whose English gloss describes another sense of the same spelling; the Thai text and pronunciation are identical and the gloss is not shown on the card. Two native-recorded sentences in the introduction use a less common word order or register (#74 ผมพูดภาษาไทยยังไม่ได้, #94 ฉันและแม่ไปดื่มกาแฟ); they are kept for their human recordings.

A related scan of all 1,370 human word clips listed 116 whose Lingopolo English gloss shares no word with the card meaning. All are the same spelling and pronunciation with a different gloss (กัน "to prevent", ขอบ "to thank", มัด "classifier for bundles"); none is a heteronym with a different pronunciation.
