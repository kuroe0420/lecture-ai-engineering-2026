# 第6回 解答

## 演習

- STEP 1 のツールの名前：直接登録ではsearch_materials、MCP経由ではglossary_search_glossary。どちらも1個で、名前・説明文・引数が表示された。
- STEP 2 の [tool call]：glossary_search_glossary({'query': '3レベル'})
- STEP 3 の [tool call]：fetch_fetch({'url': 'https://modelcontextprotocol.io/'})
- STEP 4 の [tool call]：aws_aws___search_documentation({'search_phrase': 'Amazon S3 versioning overview', 'topics': ['general']})
- 気づき・疑問：設定にfetchを追加するとツールは1個から2個、AWSを追加すると7個に増えた。エージェント本体を変えずに利用でき、用語集検索・Web要約・AWS検索はいずれもモデル応答2回だった。用語集とfetchは手元で起動するが、AWSはURLで外部のサーバーに接続する点が違った。

## 宿題

取り組んだレベル：基礎・実装・発展

### 基礎

app/mcp_server.pyでget_lecture_summaryを公開した。接続設定とエージェント本体は変えず、ツールが7個から8個に増えた。「第2回では何を学びますか？」ではglossary_get_lecture_summary({'lecture': 2})が呼ばれ、モデル応答2回で講義の要点が返った。テストは21件すべて成功した。

### 実装

app/mcp_server.pyにmake_quizを追加し、用語集から問題と答えを返すようにした。出題できる回は用語集から調べ、該当する用語がない場合は理由と選べる回をreturnで返す。エージェント側は変更していない。追加後のツールは9個だった。

| 質問 | 呼ばれたツールと引数 | 結果 |
|---|---|---|
| 第2回のクイズを1問出して | glossary_make_quiz({'lecture': 2}) | 「事前学習」の問題が返り、モデルは問題とヒントを表示した |
| 第99回のクイズを作って | glossary_make_quiz({'lecture': 99}) | 出題できない理由が返り、モデルも第1・2・3・4・6回から選ぶよう案内した |

どちらもモデル応答は2回だった。第99回では、ツールの案内が[tool return]に表示され、モデルがその内容を使って回答することを確認できた。例外で止める代わりに、次に指定できる回も返すことで、利用者が選び直せる案内になった。

正常な回に加え、第99回・第0回・用語未登録の第5回も、APIを呼ばないテストで確認した。既存分と合わせて25件すべて成功した。

### 発展

普段はVS CodeのCodexから、GitLabのIssueへの返信やMRのレビュー、SharePointの資料参照にMCPを使っている。
今回はCodexの公式資料で設定方法を調べ、演習と比較した。調査日は2026年11月23日。

| 比較項目 | 演習 | Codex |
|---|---|---|
| 設定場所・形式 | app/mcp_servers.json。JSONのmcpServers内に記載 | ユーザー共通は~/.codex/config.toml、プロジェクト用は.codex/config.toml。TOMLの[mcp_servers.サーバー名]に記載 |
| コマンドで起動 | commandとargsを指定 | 同じくcommandとargsを指定 |
| URLに接続 | urlを指定 | 同じくurlを指定し、Streamable HTTPで接続 |
| 有効範囲 | このリポジトリのapp.mcp_agentが読み込む | ユーザー共通とプロジェクト単位を選べる。プロジェクト設定は信頼済みの場合に読み込まれる |

CodexのIDE拡張からもMCPサーバーを追加でき、コマンドかURLを指定する。書式と設定場所は違うが、接続先と起動方法を登録する点は演習と同じだった。普段の環境の設定範囲は未確認だが、プロジェクト限定とユーザー共通を区別して設定できることが分かった。今回は公式資料の調査と比較までで、Codexへの新規登録や接続は行っていない。

参照：[OpenAI公式「Model Context Protocol」](https://learn.chatgpt.com/docs/extend/mcp?surface=cli)
