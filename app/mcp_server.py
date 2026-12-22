"""第6回: 用語集と各回の要点を MCP サーバーとして公開する。

使い方:
    uv run python -m app.mcp_agent --list-tools     # このサーバーが公開するツールを一覧する（APIキー不要）
    uv run python -m app.mcp_server --http          # Streamable HTTP で起動する（http://127.0.0.1:8000/mcp）

引数なしで実行すると stdio（標準入出力）で待ち受ける。これは MCP クライアント（app.mcp_agent など）が
サブプロセスとして起動する使い方なので、手で実行すると入力待ちのまま止まって見える。

第3回では tools.py の関数を agent.py に直接登録した。MCP サーバーにすると、同じ関数を
エージェントのプログラム（app/mcp_agent.py）からも、MCP に対応したほかのソフトウェアからも、
共通の手順で使えるようになる。
"""

import argparse
import json

from mcp.server.mcpserver import MCPServer

from app import tools

# サーバーの名前と説明。クライアントに表示される（設定ファイル側のキー "glossary" とは別物）
server = MCPServer(
    "aie2026-glossary",
    instructions="AIE2026（AIエンジニアリング実践講座）の用語集と各回の要点を提供する。",
)

# 第3回と同じ関数を、そのまま MCP のツールとして公開する。docstring と型ヒントが説明文になる
server.tool()(tools.search_glossary)
server.tool()(tools.get_lecture_summary)


@server.tool()
def make_quiz(lecture: int) -> str:
    """指定した回の用語集から、確認問題と答えを1問返す。

    クイズや確認問題を求められたときに使う。
    lectureには質問で指定された回番号をそのまま渡す。
    出題できない回も、このツールで確認して利用可能な回を案内する。
    """
    glossary = tools.load_glossary()
    available = sorted({entry["lecture"] for entry in glossary})
    terms = [entry for entry in glossary if entry["lecture"] == lecture]
    if not terms:
        choices = "、".join(f"第{number}回" for number in available)
        return (
            f"第{lecture}回のクイズは作れません。用語集に出題できる用語がありません。"
            f"出題できる回：{choices}。この中から回番号を指定してください。"
        )
    term = terms[0]
    return json.dumps({
        "lecture": lecture,
        "question": f"「{term['term']}」の意味は？",
        "answer": term["definition"],
    }, ensure_ascii=False)


def main() -> None:
    parser = argparse.ArgumentParser(description="用語集 MCP サーバー")
    parser.add_argument("--http", action="store_true", help="Streamable HTTP で起動する（既定は stdio）")
    args = parser.parse_args()
    if args.http:
        print("MCP サーバーを http://127.0.0.1:8000/mcp で起動します（Ctrl+C で停止）")
        server.run(transport="streamable-http")
    else:
        # stdio では標準出力がプロトコルの通信路になるので、print してはいけない
        server.run()


if __name__ == "__main__":
    main()
