"""Native Anki checks in disposable collections (never a personal profile).

Run through scripts/validate_anki.sh, which starts a Debian container with anki==26.9.3
(its wheel needs glibc >= 2.35) and mounts build/ read-write.

Checks: pilot import (30 cards, rendered, preset, first new cards in order, a real
scheduler answer with a review log); pilot -> full upgrade (history kept, 1,470 cards
added, remaining new cards in order); fresh full import (every card rendered, front
without audio or answer, back with word then sentence audio, every media file present);
re-import creates no duplicates; a content correction with unchanged identity updates
the note and keeps its scheduling. Writes build/anki-validation.json and
build/Native_Anki_Preview.html (backend-rendered answers for a few cards).
"""
from __future__ import annotations

import json
import re
import tempfile
from pathlib import Path

from anki import buildinfo
from anki import import_export_pb2 as ie
from anki.collection import Collection
from anki.scheduler.v3 import CardAnswer

BUILD = Path('/work/build')
DECK = 'Thai From Zero 1.5K'
FULL = BUILD / 'Thai_From_Zero_1.5K.apkg'
PILOT = BUILD / 'Thai_From_Zero_1.5K_Pilot.apkg'
CORRECTION = BUILD / 'validation' / 'correction.apkg'
SHOW = ['สวัสดี', 'กิน', 'ห้องน้ำ', 'ทราบ', 'ผม#hair', 'เจ๋ง']


def do_import(col: Collection, path: Path):
    return col.import_anki_package(ie.ImportAnkiPackageRequest(
        package_path=str(path), options=ie.ImportAnkiPackageOptions(
            with_scheduling=False, with_deck_configs=True,
            update_notes=ie.IMPORT_ANKI_PACKAGE_UPDATE_CONDITION_IF_NEWER,
            update_notetypes=ie.IMPORT_ANKI_PACKAGE_UPDATE_CONDITION_IF_NEWER)))


def check_collection(col: Collection, expected_ids: list[str]) -> dict:
    assert col.card_count() == len(expected_ids), col.card_count()
    rows = col.db.all('select c.id, c.due from cards c order by c.due')
    ids = [col.get_card(cid).note()['ID'] for cid, _ in rows]
    assert ids == expected_ids, 'card order differs from teaching order'
    media_dir = Path(col.media.dir())
    for cid, _ in rows:
        card = col.get_card(cid)
        q, a = card.question(), card.answer()
        assert q and a and '{{' not in q and '{{' not in a, cid
        assert not card.question_av_tags(), 'front has audio'
        assert 'id="answer"' not in q and 'class="meaning"' not in q, 'front shows the answer'
        tags = card.answer_av_tags()
        note = card.note()
        assert [t.filename for t in tags] == [re.search(r'\[sound:([^\]]+)\]', note['WordAudio']).group(1),
                                             re.search(r'\[sound:([^\]]+)\]', note['SentenceAudio']).group(1)], cid
        for t in tags:
            assert (media_dir / t.filename).is_file(), t.filename
    for font in ('_NotoSansThaiLooped-Regular.ttf', '_NotoSansThai-Regular.ttf', '_NotoSans-Regular.ttf'):
        assert (media_dir / font).is_file(), font
    did = col.decks.id_for_name(DECK)
    col.decks.select(did)
    conf = col.decks.config_dict_for_deck_id(did)
    assert conf['name'] == 'Thai From Zero 1.5K · 3 a day', conf['name']
    assert conf['new']['perDay'] == 3 and conf['rev']['perDay'] == 9999
    assert (conf['newMix'], conf['newGatherPriority'], conf['newSortOrder']) == (1, 1, 1)
    queue = col.sched.get_queued_cards(fetch_limit=3)
    first = [col.get_card(q.card.id).note()['ID'] for q in queue.cards]
    assert first == expected_ids[:3], first
    return {'cards': col.card_count(), 'rendered_cards': len(rows), 'preset': conf['name'], 'new_per_day': 3,
            'reviews_per_day': 9999, 'first_new_cards': first, 'front_without_audio_or_answer': True,
            'back_word_then_sentence_audio': True, 'all_media_present': True}


def main():
    notes = json.loads((BUILD / 'notes.json').read_text(encoding='utf-8'))
    ids = [n['id'] for n in notes]
    report = {'anki_version': buildinfo.version, 'personal_collection_opened': False}
    root = BUILD / 'validation'
    root.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        col = Collection(str(Path(tmp) / 'collection.anki2'))
        try:
            do_import(col, PILOT)
            report['pilot'] = check_collection(col, ids[:30])
            queued = col.sched.get_queued_cards(fetch_limit=1).cards[0]
            card = col.get_card(queued.card.id)
            card.start_timer()
            col.sched.answer_card(col.sched.build_answer(card=card, states=queued.states, rating=CardAnswer.GOOD))
            reviewed = col.get_card(card.id)
            before = (reviewed.id, reviewed.type, reviewed.queue, reviewed.due, reviewed.ivl, reviewed.reps, reviewed.left)
            revlog = col.db.all('select * from revlog where cid=?', card.id)
            assert revlog and reviewed.reps == 1
            report['pilot']['scheduler_answer'] = {'card': reviewed.note()['ID'], 'review_log_rows': len(revlog)}
            result = do_import(col, FULL)
            after = col.get_card(card.id)
            assert before == (after.id, after.type, after.queue, after.due, after.ivl, after.reps, after.left)
            assert revlog == col.db.all('select * from revlog where cid=?', card.id)
            assert col.card_count() == 1500
            remaining = [col.get_card(cid).note()['ID'] for cid in col.db.list('select id from cards where queue=0 order by due')]
            assert remaining == ids[1:], 'remaining new cards out of order'
            report['upgrade'] = {'cards_after': col.card_count(), 'new_notes_added': len(result.log.new),
                                 'review_history_preserved': True, 'remaining_new_in_teaching_order': True}
            assert len(result.log.new) == 1470, len(result.log.new)
            result = do_import(col, FULL)
            assert col.card_count() == 1500 and not result.log.new
            report['reimport'] = {'cards_after': col.card_count(), 'new_notes_added': 0, 'duplicates': 0}
            if CORRECTION.exists():
                result = do_import(col, CORRECTION)
                fixed = col.get_card(card.id)
                note = fixed.note()
                assert note['Meaning'].endswith('(corrected)'), note['Meaning']
                assert (fixed.id, fixed.type, fixed.queue, fixed.due, fixed.ivl, fixed.reps) == before[:6]
                assert col.card_count() == 1500
                report['content_correction'] = {'note_updated': True, 'scheduling_preserved': True,
                                                'updated_notes': len(result.log.updated)}
        finally:
            col.close()
        fresh = Collection(str(Path(tmp) / 'fresh.anki2'))
        try:
            do_import(fresh, FULL)
            report['full'] = check_collection(fresh, ids)
            css = fresh.models.by_name('Thai From Zero 1.5K · Vocabulary')['css']
            sections = []
            for cid in fresh.find_cards(f'"deck:{DECK}"'):
                c = fresh.get_card(cid)
                if c.note()['ID'] in SHOW:
                    tags = c.answer_av_tags()
                    body = re.sub(r'\[anki:play:a:(\d+)\]', lambda m: f'<audio controls preload="none" src="{tags[int(m.group(1))].filename}"></audio>', c.answer())
                    sections.append(f'<section class="card" data-id="{c.note()["ID"]}">{body}</section>')
            (BUILD / 'Native_Anki_Preview.html').write_text(
                '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                f'<title>Native Anki rendering</title><style>{css} body{{margin:0}} section{{border-bottom:2px solid #999}}</style></head><body>'
                + ''.join(sections) + '</body></html>', encoding='utf-8')
            report['native_preview_cards'] = len(sections)
        finally:
            fresh.close()
    (BUILD / 'anki-validation.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
