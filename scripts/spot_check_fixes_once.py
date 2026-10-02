"""Apply fixes found by the 50-note spot-check and the duplicate-note scan (kept for the record).

Sentence notes that repeat the word note are removed or shortened (both are shown in the
same Notes box); classifiers are aligned with Wiktionary where both forms are common.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOTE_FIXES = {
    # entry id: new sentence note ('' removes it)
    'ไหน': '', 'สู้': '', 'ภาพยนตร์': '', 'เรื่อง': '', 'ขวด': '', 'ชาม': '', 'คู่': '', 'ข่าว': '', 'นาย': '',
    'พระ': '', 'เออ': '', 'ลุง': '', 'เครื่อง': '', 'เลี้ยง': '', 'ป้า': '', 'สวม': '', 'อรุณสวัสดิ์': '',
    'ยา': 'Literally "eat medicine".', 'ไหม้': 'ไข่ดาว "fried egg".', 'ทราบ': 'Casually people say ไม่รู้.',
    # Second pass: sentence notes that repeated the word note (looser scan, reviewed one by one).
    'สวัสดี': 'A man is speaking.', 'ฉัน': '', 'สบายดี': '', 'อาจ': '', 'รับ': '', 'หน้า': 'หน้า here means "in front of".',
    'ไฟ': '', 'ทอด': 'The cooking word follows the food.', 'เที่ยว': '', 'แก': '', 'สามารถ': '', 'อย่างไร': '',
    'แห่ง': '', 'เดียว': 'Here คนเดียว means "only one (person)".', 'ติด': 'Literally "cars stuck".', 'ใบ': '',
    'ขอบใจ': '', 'ยิ่ง': '', 'ช่วง': '', 'เลิก': 'เลิก + verb: "quit doing something".',
    'ตัด': 'Here ผม means "hair", not "I".', 'ค่อย': '', 'ฝาก': '', 'รวม': '', 'ไหว': '', 'คอ': '', 'ก็ได้': '',
    'อารมณ์': '', 'มัก': '', 'แถว': '', 'แพ้': '', 'โดน': '', 'รบกวน': '', 'ต้อนรับ': '', 'ทาน': '', 'หวัด': '',
    'ป้าย': 'Literally "bus sign".', 'สูบ': 'Here สูบ alone means "smoke (cigarettes)".', 'สนิท': '',
    'นิสัย': 'Literally "good character".', 'ประโยชน์': '', 'เบอร์': '', 'สุนัข': 'Common on signs.',
    'ขณะ': 'ขณะ links two actions happening at the same time.', 'หลง': '', 'ดับ': '', 'วาด': '',
    'ย่าง': 'Here ย่าง is the verb: "grill (the chicken)".', 'ฉีด': '', 'น้ำใจ': '',
}
CLASSIFIERS = {'ตา': 'ข้าง/ดวง', 'พัดลม': 'ตัว/เครื่อง', 'กล้อง': 'ตัว/กล้อง', 'ไส้กรอก': 'ชิ้น/อัน',
               'เส้นทาง': 'เส้นทาง/เส้น'}


def main():
    seen = set()
    for path in sorted((ROOT / 'data' / 'examples').glob('*.txt')):
        lines = path.read_text(encoding='utf-8').splitlines()
        for i, line in enumerate(lines):
            if line.startswith('#') or not line.strip():
                continue
            parts = [p.strip() for p in line.split('|')]
            parts += [''] * (5 - len(parts))
            if parts[0] in NOTE_FIXES:
                parts[3] = NOTE_FIXES[parts[0]]
                lines[i] = ' | '.join(parts[:5])
                seen.add(parts[0])
        path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    assert seen == set(NOTE_FIXES), set(NOTE_FIXES) - seen
    path = ROOT / 'data' / 'wordlist.txt'
    lines = path.read_text(encoding='utf-8').splitlines()
    done = set()
    for i, line in enumerate(lines):
        if line.startswith('#'):
            continue
        parts = [p.strip() for p in line.split('|')]
        if parts[0] in CLASSIFIERS:
            parts[4] = CLASSIFIERS[parts[0]]
            lines[i] = ' | '.join(parts)
            done.add(parts[0])
    assert done == set(CLASSIFIERS)
    path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('fixed notes', len(seen), 'classifiers', len(done))


if __name__ == '__main__':
    main()
