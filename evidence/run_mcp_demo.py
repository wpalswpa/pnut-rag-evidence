"""피넛 약관 조회 MCP 서버를 실제 MCP 클라이언트로 불러 호출 기록을 남긴다.

서버 코드는 비공개 서비스 저장소에 있으므로, 이 스크립트는 그 저장소와 약관 DB가 있는
작성자 컴퓨터에서만 다시 돌릴 수 있다. 공개 저장소의 검사(tests/test_evidence.py)는
이 스크립트가 남긴 evidence/mcp-demo.json 의 내용을 확인한다.

필요한 환경 변수
- PNUT_DIR: 서비스 저장소 경로(서버를 `python -m app.mcp_terms` 로 띄운다)
- TERMS_MCP_DB_URL: 읽기 전용 계정 접속 주소(기록에 남기지 않는다)
"""
import asyncio
import hashlib
import json
import os
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

OUT = Path(__file__).with_name("mcp-demo.json")
KST = timezone(timedelta(hours=9))


def size(result) -> int:
    """도구 한 번 응답이 AI에게 넘어가는 글자 수(JSON 본문 기준)."""
    return sum(len(c.text) for c in result.content if getattr(c, "text", None))


async def main() -> None:
    pnut = Path(os.environ["PNUT_DIR"]).resolve()
    python = pnut / ".venv" / "bin" / "python"
    env = {k: v for k, v in os.environ.items()}
    params = StdioServerParameters(command=str(python), args=["-m", "app.mcp_terms"], env=env, cwd=str(pnut))
    steps = []

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as s:
            init = await s.initialize()
            tools = [t.name for t in (await s.list_tools()).tools]

            async def call(label, name, args):
                r = await s.call_tool(name, args)
                steps.append({"label": label, "tool": name, "args": args, "is_error": r.is_error,
                              "response_chars": size(r),
                              "result": r.structured_content if not r.is_error else None,
                              "message": r.content[0].text if r.is_error else None})
                return r

            docs = await call("1 약관 고르기", "list_documents",
                              {"company": "KB손해보험", "product_query": "금쪽같은 자녀보험"})
            doc = docs.structured_content["documents"][0]["doc_id"]
            await call("2 목차 보기", "list_riders", {"doc_id": doc, "rider_query": "골절"})
            hits = await call("3 조항 찾기", "search_clauses", {"query": "골절 진단을 받았어요", "doc_ids": [doc]})
            pay = next((h for h in hits.structured_content["hits"] if h["role"] == "payment"),
                       hits.structured_content["hits"][0])
            await call("4 원문 읽기", "get_clause", {"chunk_id": pay["chunk_id"], "neighbor_window": 1})
            await call("장치: 분량 상한", "list_riders", {"doc_id": doc, "limit": 200})
            await call("장치: 순서 건너뛰기", "list_riders", {"doc_id": "없는판본"})

    # 비교용: 고른 약관 전체를 통째로 넘겼다면의 분량(읽기 전용 계정으로 직접 센다)
    import psycopg
    doc_id = steps[3]["result"]["doc_id"]
    with psycopg.connect(os.environ["TERMS_MCP_DB_URL"]) as con:
        full_chars, = con.execute("select sum(length(text)) from sections where rowid in "
                                  "(select distinct row from rider_rows where doc = %s)", (doc_id,)).fetchone()
        last_page, = con.execute("select max(page) from rider_rows where doc = %s", (doc_id,)).fetchone()
    code = (pnut / "app" / "mcp_terms.py").read_bytes()
    record = {
        "recorded_at": datetime.now(KST).isoformat(timespec="seconds"),
        "client": "MCP Python SDK ClientSession, stdio",
        "server_name": init.server_info.name,
        "server_code_sha256": hashlib.sha256(code).hexdigest(),
        "tools": tools,
        "whole_document": {"doc_id": doc_id, "text_chars": full_chars, "last_page": last_page},
        "four_step_chars": sum(st["response_chars"] for st in steps[:4]),
        "steps": steps,
    }
    OUT.write_text(json.dumps(record, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for st in steps:
        print(st["label"], st["tool"], "오류" if st["is_error"] else "정상", st["response_chars"], "자", file=sys.stderr)


if __name__ == "__main__":
    asyncio.run(main())
