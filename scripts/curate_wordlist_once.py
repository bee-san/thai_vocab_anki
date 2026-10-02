"""One-off curation edit of data/wordlist.txt (kept for the record of decisions)."""
from pathlib import Path

PATH = Path(__file__).resolve().parents[1] / 'data' / 'wordlist.txt'
REMOVE = {'กลายพันธุ์', 'กับข้าว', 'สามสิบ'}
# Common compounds go right after their parts, so earlier examples never contain a
# hidden later headword (e.g. แล้ว|ก็ before แล้วก็ is introduced).
MOVES = [('คืนนี้', 'คืน'), ('ตรงนั้น', 'ตรงนี้'), ('ที่แล้ว', 'วันอาทิตย์'), ('แล้วก็', 'ด้วยกัน'),
         ('เปล่า', 'เถอะ'), ('หรือเปล่า', 'เปล่า'), ('น่าจะ', 'น่า'), ('มากกว่า', 'กว่า'),
         ('ตอนนั้น', 'ตอน'), ('เกินไป', 'เกิน'), ('พ่อแม่', 'พ่อ'), ('ข้างใน', 'ข้าง'),
         ('ข้างนอก', 'ข้างใน'), ('ข้างหน้า', 'ข้างนอก'), ('ข้างหลัง', 'ข้างหน้า'), ('ข้างบน', 'ข้างหลัง'),
         ('ข้างล่าง', 'ข้างบน'), ('ร้านกาแฟ', 'ร้านอาหาร'), ('ห้องนอน', 'ห้อง'), ('ข้าวผัด', 'ผัด')]
ADDS = [
    ('ใช่ไหม | part | …, right? (checking question) | right? | | Asks for confirmation: คุณเป็นครูใช่ไหม "You\'re a teacher, right?" | particle question', 'ไม่เป็นไร'),
    ('สบายดี | adj | fine; well | fine | | สบายดีไหม "How are you?" สบายดี "I\'m fine". | greetings feeling', 'สบาย'),
    ('เมื่อคืน | n | last night | last night | | | time', 'คืนนี้'),
    ('เดินเล่น | v | to go for a walk; to stroll | stroll | | | action', 'เดิน'),
    ('ผัดไทย | n | pad thai | pad thai | จาน | | food', 'ข้าวผัด'),
    ('ต้มยำ | n | tom yum (hot and sour soup) | tom yum | ถ้วย | | food', 'ต้ม'),
    ('แปรงฟัน | v | to brush one\'s teeth | brush teeth | | | home', 'ฟัน'),
    ('ยาสีฟัน | n | toothpaste | toothpaste | หลอด | | home', 'แปรงฟัน'),
    ('ทำความสะอาด | v | to clean | clean | | | home', 'สกปรก'),
    ('ยินดีด้วย | intj | congratulations | congratulations | | | greetings', 'ยินดี'),
    ('เป็นห่วง | v | to be worried (about someone) | be worried | | | feeling', 'ห่วง'),
    ('เงินทอน | n | change (money given back) | change | | | money', 'ทอน'),
    ('อีเมล | n | email | email | ฉบับ | | communication', 'ข้อความ'),
    ('สงกรานต์ | n | Songkran (Thai New Year, April) | Songkran | | Famous for its water fights. | time', 'ปีใหม่'),
    ('เพื่อนร่วมงาน | n | colleague | colleague | คน | | work people', 'ร่วม'),
    ('ลูกพี่ลูกน้อง | n | cousin | cousin | คน | | family', 'ญาติ'),
    ('หนังสือเดินทาง | n | passport | passport | เล่ม | Everyday speech also says พาสปอร์ต. | travel', 'เดินทาง'),
]


def key(line: str) -> str:
    return line.split('|')[0].strip()


def main():
    raw = PATH.read_text(encoding='utf-8').splitlines()
    header = [l for l in raw if l.startswith('#')]
    body = [l for l in raw if l.strip() and not l.startswith('#') and key(l) not in REMOVE]
    for word, after in MOVES:
        line = next(l for l in body if key(l) == word)
        body.remove(line)
        body.insert(next(i for i, l in enumerate(body) if key(l) == after) + 1, line)
    for line, after in ADDS:
        assert key(line) not in {key(l) for l in body}, line
        body.insert(next(i for i, l in enumerate(body) if key(l) == after) + 1, line)
    PATH.write_text('\n'.join(header + body) + '\n', encoding='utf-8')
    print('entries', len(body))


if __name__ == '__main__':
    main()
