"""Card templates and styling for the Thai From Zero 1.5K note type.

Design rules (README §6): Thai first, answer hidden on the front, romanisation behind a
tap-to-reveal <details> on both sides (works without JavaScript), separate labelled
audio, tone chips with text labels, cream/teal light theme and a separately tuned dark
theme, no remote assets. The optional script only remembers whether the romanisation
toggle was last open. To show romanisation permanently, add this line to Styling:
    .roman-always{display:block} details.roman{display:none}
"""

FIELDS = [
    'ID', 'Position', 'Thai', 'Meaning', 'PartOfSpeech', 'Classifier', 'Paiboon', 'RTGS', 'IPA', 'ReadAs',
    'OtherPronunciations', 'Syllables', 'ToneRules', 'Compound', 'Sentence', 'SentenceRoman', 'SentenceMeaning',
    'WordByWord', 'Notes', 'WordAudio', 'SentenceAudio', 'WordAudioInfo', 'SentenceAudioInfo', 'Frequency',
    'Stage', 'Credits',
]

ROMAN_SCRIPT = '''<script>
(function(){try{var k='th15k-roman-open',open=localStorage.getItem(k)==='1';
document.querySelectorAll('details.roman').forEach(function(x){if(open)x.open=true;
x.addEventListener('toggle',function(){localStorage.setItem(k,x.open?'1':'0');});});}catch(e){}})();
</script>'''

ROMAN = '''<div class="roman-word">{{Paiboon}}</div>
<div class="roman-rtgs"><abbr title="Royal Thai General System: the official romanisation on road signs. It marks neither tone nor vowel length.">RTGS</abbr> {{RTGS}}</div>
<div class="roman-sentence">{{SentenceRoman}}</div>'''

ROMAN_BLOCK = ('<details class="roman"><summary>Romanisation</summary><div class="roman-body">' + ROMAN
               + '</div></details>\n<div class="roman-always"><div class="roman-body">' + ROMAN + '</div></div>')

HEAD = '''<div class="topline"><span class="deckname">Thai From Zero · 1.5K</span><span class="pos-no">#{{Position}}</span></div>
<div class="target thai" lang="th">{{Thai}}</div>
<div class="sentence thai" lang="th">{{Sentence}}</div>'''

FRONT = ('<div class="th15k front">\n' + HEAD + '\n<div class="prompt">What does this mean here?</div>\n'
         + ROMAN_BLOCK + '\n</div>\n' + ROMAN_SCRIPT)

BACK = ('<div class="th15k back">\n' + HEAD + '\n' + ROMAN_BLOCK + '''
<hr id="answer">
<div class="meaning">{{Meaning}}</div>
<div class="grammar"><span class="pos">{{PartOfSpeech}}</span>{{#Classifier}}<span class="clf">classifier <span class="thai" lang="th">{{Classifier}}</span></span>{{/Classifier}}</div>
<div class="audio-row"><span class="audio-name">Word</span>{{WordAudio}}<span class="audio-info">{{WordAudioInfo}}</span></div>
<div class="audio-row"><span class="audio-name">Sentence</span>{{SentenceAudio}}<span class="audio-info">{{SentenceAudioInfo}}</span></div>
{{#ReadAs}}<div class="readas">Read as <span class="thai" lang="th">{{ReadAs}}</span></div>{{/ReadAs}}
<div class="sylls" aria-label="Syllables, tones and consonant classes">{{Syllables}}</div>
<div class="translation">{{SentenceMeaning}}</div>
{{#Notes}}<div class="notes">{{Notes}}</div>{{/Notes}}
<details class="more"><summary>Word by word</summary>{{WordByWord}}</details>
<details class="more"><summary>Spelling → tone</summary>{{ToneRules}}{{#Compound}}<p class="compound">Built from {{Compound}}</p>{{/Compound}}</details>
<details class="more"><summary>More</summary>
<p class="modern thai" lang="th">{{Thai}}</p><p class="small">The same word in a modern loopless font, as on signs and screens.</p>
<p class="small">IPA {{IPA}}</p>
{{#OtherPronunciations}}<p class="small">Also heard: {{OtherPronunciations}}</p>{{/OtherPronunciations}}
<p class="small">{{Frequency}} Stage: {{Stage}}.</p>
<p class="small credits">{{Credits}}</p>
</details>
</div>
''' + ROMAN_SCRIPT)

CSS = '''
@font-face{font-family:"TH15K Looped";src:url("_NotoSansThaiLooped-Regular.ttf")}
@font-face{font-family:"TH15K Modern";src:url("_NotoSansThai-Regular.ttf")}
@font-face{font-family:"TH15K Sans";src:url("_NotoSans-Regular.ttf")}
.card{--paper:#fbf8f1;--ink:#1f2b29;--muted:#56655f;--line:#ddd5c3;--panel:#f2ede1;--accent:#1d6f63;
 --hl:#8a4b08;--hl-bg:#fbe9c8;--chip:#ffffff;
 margin:0;padding:0;background:var(--paper);color:var(--ink);
 font-family:"TH15K Sans","TH15K Looped",system-ui,sans-serif;font-size:18px;line-height:1.55;text-align:left}
.card.nightMode,.card.night_mode,.nightMode .card,.night_mode .card{--paper:#14201e;--ink:#e8efe9;--muted:#a9bbb3;
 --line:#364b44;--panel:#1c2c28;--accent:#7fd3bf;--hl:#ffd28a;--hl-bg:#3b3020;--chip:#1f302c}
.th15k{max-width:640px;margin:0 auto;padding:18px 18px 28px;box-sizing:border-box}
.thai{font-family:"TH15K Looped","TH15K Sans",sans-serif;line-height:1.9}
.topline{display:flex;justify-content:space-between;font-size:12px;letter-spacing:.06em;color:var(--muted);
 text-transform:uppercase;border-top:3px solid var(--accent);padding-top:8px}
.target{font-size:clamp(44px,13vw,72px);text-align:center;margin:10px 0 4px;overflow-wrap:anywhere}
.sentence{font-size:clamp(22px,6.2vw,28px);text-align:center;margin:0 0 6px;overflow-wrap:anywhere}
.hl{font-weight:700;color:var(--hl);background:var(--hl-bg);border-radius:4px;text-decoration:underline;
 text-decoration-thickness:2px;text-underline-offset:.32em;padding:0 2px}
.prompt{text-align:center;font-size:15px;color:var(--muted);margin:10px 0 4px}
details.roman{text-align:center;margin:8px auto 0;font-size:15px}
.roman-always{display:none;text-align:center;margin:8px auto 0;font-size:15px}
details summary{cursor:pointer;color:var(--accent);font-weight:600;padding:8px 0;min-height:24px}
.roman-body{background:var(--panel);border-radius:10px;padding:8px 14px;margin-top:2px;display:inline-block;max-width:100%;box-sizing:border-box}
.roman-word{font-size:20px}.roman-rtgs,.roman-sentence{font-size:15px;color:var(--muted)}
abbr{text-decoration:none;font-size:11px;border:1px solid var(--line);border-radius:4px;padding:0 4px}
hr#answer{border:none;border-top:1px solid var(--line);margin:16px 0 14px}
.meaning{font-size:26px;font-weight:700;color:var(--accent);line-height:1.3}
.grammar{font-size:14px;color:var(--muted);margin:4px 0 10px}
.grammar .pos{font-style:italic}.grammar .clf{margin-left:10px}.grammar .clf .thai{font-size:17px;color:var(--ink)}
.audio-row{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;margin:6px 0;font-size:13px}
.audio-name{font-weight:700;min-width:64px}
.audio-info{color:var(--muted)}.audio-info a{color:inherit}
.audio-info .kind{display:inline-block;border:1px solid var(--line);border-radius:999px;padding:0 8px;margin-right:4px;color:var(--ink)}
.readas{font-size:15px;color:var(--muted);margin:10px 0 0}.readas .thai{font-size:21px;color:var(--ink)}
.sylls{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 6px}
.syl{display:flex;flex-direction:column;align-items:center;background:var(--chip);border:1px solid var(--line);
 border-radius:12px;padding:4px 10px 6px;min-width:64px}
.syl-thai{font-size:24px;line-height:1.75}
.syl-tone{font-size:13px;display:flex;align-items:center;gap:4px}
.syl-class{font-size:11px;color:var(--muted)}
.contour{width:30px;height:16px}.contour .guide{stroke:currentColor;opacity:.3;fill:none;stroke-width:1.5}
.contour .line{stroke:var(--accent);fill:none;stroke-width:3.2;stroke-linecap:round}
.translation{font-size:18px;margin:12px 0 4px}
.notes{background:var(--panel);border-radius:12px;padding:10px 14px;font-size:15px;margin:10px 0;line-height:1.75}
details.more{border-top:1px solid var(--line);font-size:15px}
details.more[open]{padding-bottom:8px}
ul.wordlist{list-style:none;padding:0;margin:4px 0}
ul.wordlist li{display:flex;flex-wrap:wrap;gap:2px 10px;align-items:baseline;padding:2px 0;border-bottom:1px dashed var(--line)}
ul.wordlist .thai{font-size:20px;min-width:3.5em}ul.wordlist .wb-roman{color:var(--muted);font-size:14px}
ul.wordlist .wb-target .thai{font-weight:700;color:var(--hl)}
ul.rules{padding-left:18px;margin:6px 0}ul.rules li{margin:3px 0}ul.rules .thai{font-size:19px;margin-right:6px}
.modern{font-family:"TH15K Modern",sans-serif;font-size:38px;margin:4px 0 0}
.small{font-size:13px;color:var(--muted);margin:4px 0}.small a,.credits a{color:inherit}
.card audio{height:36px;max-width:100%}
.replay-button svg{width:34px;height:34px}.replay-button svg circle{fill:var(--accent)}.replay-button svg path{fill:var(--paper)}
@media (max-width:400px){.th15k{padding:14px 12px 22px}.meaning{font-size:23px}.syl{min-width:56px;padding:3px 8px}}
'''
