"""evidence/mcp-demo.json 의 값만으로 호출 기록 그림을 만든다."""
import json, sys, html
from pathlib import Path
from playwright.sync_api import sync_playwright
d = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")); out = sys.argv[2]
s = d["steps"]; e = html.escape
doc = s[0]["result"]["documents"][0]
riders = s[1]["result"]["riders"]; hits = s[2]["result"]["hits"]; cl = s[3]["result"]
cap, hint = s[4], s[5]
c = lambda n: f"{n:,}"
flat = " ".join(cl["text"].split())
first_sentence = flat[: flat.index("지급합니다.") + len("지급합니다.")]
rows = [
 ("1", "약관 고르기", "list_documents", f"<b>{e(doc['product'])}</b><span>판매 시작 {doc['sale_start']} · 특약 {doc['rider_count']}개</span>", s[0]["response_chars"]),
 ("2", "목차 보기", "list_riders", "<b>" + " · ".join(e(r['rider']) for r in riders[:3]) + f" …</b><span>특약 {doc['rider_count']}개 중 골절 관련 {len(riders)}개, 이름과 쪽 번호만</span>", s[1]["response_chars"]),
 ("3", "조항 찾기", "search_clauses", "".join(f"<div class='hit'><i>{e(h['rider'])} · {h['page']}쪽</i>{e(h['snippet'][:30])}…</div>" for h in hits[:3]) + f"<span>발췌 {len(hits)}건, 모두 같은 약관 안</span>", s[2]["response_chars"]),
 ("4", "원문 읽기", "get_clause", f"<b>{e(cl['rider'])} · {cl['page']}쪽</b><div class='quote'>{e(first_sentence)}</div><span>고른 조항 원문과 같은 특약 안의 앞뒤 조각</span>", s[3]["response_chars"]),
]
whole = d["whole_document"]["text_chars"]; four = d["four_step_chars"]
pct = four / whole * 100
body = "".join(f"""<div class="row"><div class="n">{n}</div><div class="nm"><b>{nm}</b><code>{tool}</code></div><div class="got">{got}</div><div class="ch">{c(ch)}자</div></div>""" for n, nm, tool, got, ch in rows)
page = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css');
body{{margin:0;background:#fff;font-family:Pretendard,'Apple SD Gothic Neo',sans-serif;color:#0F172A}}
#fig{{width:1080px;padding:28px 32px 26px;box-sizing:border-box}}
h1{{font-size:22px;margin:0;letter-spacing:-.3px}} .sub{{margin-top:6px;font-size:13.5px;color:#64748B}}
.row{{display:grid;grid-template-columns:34px 150px 1fr 92px;gap:14px;align-items:start;padding:14px 0;border-bottom:1px solid #E2E8F0}}
.row:first-of-type{{border-top:2px solid #0F172A;margin-top:16px}}
.n{{width:26px;height:26px;border-radius:50%;background:#1D4ED8;color:#fff;font-weight:700;font-size:13px;display:flex;align-items:center;justify-content:center}}
.nm b{{display:block;font-size:15px}} .nm code{{display:block;margin-top:3px;font-size:11.5px;color:#64748B;font-family:Menlo,monospace}}
.got b{{display:block;font-size:13.5px;font-weight:600;line-height:1.45}} .got span{{display:block;margin-top:4px;font-size:12.5px;color:#1D4ED8;font-weight:600}}
.hit{{font-size:12.5px;line-height:1.5;color:#334155}} .hit i{{font-style:normal;font-weight:600;color:#0F172A;margin-right:6px}}
.quote{{margin-top:5px;padding:7px 10px;background:#F1F5F9;border-left:3px solid #1D4ED8;font-size:12.5px;line-height:1.55;color:#334155}}
.ch{{text-align:right;font-size:15px;font-weight:700;font-variant-numeric:tabular-nums}}
.cmp{{margin-top:18px}} .cmp p{{margin:0 0 8px;font-size:14px;font-weight:700}}
.bar{{display:grid;grid-template-columns:150px 1fr;gap:12px;align-items:center;font-size:13px;margin-top:6px}}
.t{{position:relative;height:18px}} .t i{{position:absolute;left:0;top:0;bottom:0;border-radius:0 4px 4px 0}}
.t em{{position:absolute;top:0;line-height:18px;font-style:normal;font-weight:700;font-size:12.5px}}
.guard{{margin-top:16px;display:grid;grid-template-columns:1fr 1fr;gap:12px}}
.g{{border:1px solid #E2E8F0;border-radius:8px;padding:10px 12px;font-size:12.5px;line-height:1.5;color:#334155}} .g b{{display:block;color:#0F172A;font-size:13px;margin-bottom:3px}}
.g code.msg{{display:block;margin-top:4px;font-family:Menlo,monospace;font-size:11.5px;color:#1D4ED8}}
.foot{{margin-top:14px;font-size:11.5px;color:#94A3B8}}
</style></head><body><div id="fig">
<h1>AI가 1,344쪽 약관에서 필요한 조항만 읽은 실제 호출 기록</h1>
<div class="sub">질문 "골절 진단을 받았어요" · 약관 DB에 MCP 클라이언트로 접속해 기록 · {d['recorded_at'][:10]}</div>
{body}
<div class="cmp"><p>AI가 받은 글은 약관 원문 전체의 {pct:.1f}%였습니다</p>
<div class="bar"><span>약관 원문 전체</span><div class="t"><i style="width:100%;background:#CBD5E1"></i><em style="right:8px">{c(whole)}자</em></div></div>
<div class="bar"><span>네 번 호출로 받은 글</span><div class="t"><i style="width:{max(pct,0.4):.2f}%;background:#1D4ED8"></i><em style="left:calc({max(pct,0.4):.2f}% + 8px)">{c(four)}자</em></div></div></div>
<div class="guard">
<div class="g"><b>목록이 길면 나눠 넘김</b>특약 200개를 한 번에 달라고 하자 {len(cap['result']['riders'])}개에서 끊고, 이어 읽을 위치({cap['result']['next_offset']})를 돌려줬습니다.</div>
<div class="g"><b>순서를 건너뛰면 다음 할 일을 알려 줌</b>없는 약관을 넣자 오류 대신 다음 할 일을 돌려줬습니다.<code class="msg">{e(hint['message'].split(': ',1)[1].split('. ',1)[1])}</code></div>
</div>
<div class="foot">글자 수는 AI가 실제로 받은 응답의 길이입니다. 전체 기록: evidence/mcp-demo.json</div>
</div></body></html>"""
Path(out).with_suffix(".html").write_text(page, encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 800}, device_scale_factor=2)
    pg.goto(Path(out).with_suffix(".html").resolve().as_uri(), wait_until="networkidle")
    pg.locator("#fig").screenshot(path=out); b.close()
print("ok", round(pct, 2))
