# 第7回 解答

## 演習

Windowsのローカル環境からTerraformでデプロイした。

- plan：Plan: 36 to add, 0 to change, 0 to destroy.
- apply：Apply complete! Resources: 36 added, 0 changed, 0 destroyed.
- CloudFrontの配信ID：E38Q7PYQ4S5WHN
- 認証なしのAPI応答：HTTP/1.1 401 Unauthorized

Lambdaの作成計画は以下のとおり。アカウントIDは伏せた。

```text
# aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "wLaoooYIl62rRhr3LpcUN2ME5TSAPDCbkJJ6kz9TmP8="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }
```

招待メールから初回ログインし、パスワードを設定した。「生成AIを業務で使うときの注意点を3つ教えてください。」と質問すると、著作権、データプライバシー、出力の信頼性についての回答が返った。

ログの抜粋：

```text
2026-12-07T01:47:19 Using model: us.amazon.nova-lite-v1:0
usage: {"inputTokens": 18, "outputTokens": 251, "totalTokens": 269, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}
2026-12-07T01:47:22 REPORT RequestId: 761cfee3-d9e4-47d1-9710-f4793041ddf5 Duration: 4271.14 ms Billed Duration: 4616 ms Memory Size: 128 MB Max Memory Used: 90 MB Init Duration: 344.61 ms
```

ログの時刻はUTCで、回答時刻は日本時間の10時47分ごろ。Durationは4271.14msで、初回起動は別に344.61msかかった。課金対象時間は4616msだった。

## 宿題

取り組んだ範囲：基礎・実装。

### 動作・公開範囲・構成

ログイン後の回答と、認証情報なしではAPIが401になることを確認した。画面自体にはアクセスできるが、チャットAPIにはCognitoの認証が必要になる。自由なサインアップは許可せず、設定したメールアドレスの利用者を招待する構成とした。

| 役割 | AWSリソース |
|---|---|
| 画面の保存・配信 | S3、CloudFront |
| ログイン・APIの認証 | Cognito、API Gatewayの認証設定 |
| リクエストの受け付け | API Gateway |
| チャット処理 | Lambda（128MB、タイムアウト30秒） |
| 回答の生成 | BedrockのNova Lite |
| 実行ログ | CloudWatch Logs（保持7日） |
| Terraformの状態管理 | アプリ用とは別のS3バケット |

### 月額試算

利用者100人が1日10回、月20日使うと仮定すると、月20,000回になる。1回あたりの入力18・出力251トークンは、今回のログの実測値を使った。

Nova Liteの入力100万トークンあたり0.06米ドル、出力100万トークンあたり0.24米ドルを前提に計算する。

20,000 ×（18 × 0.06 ÷ 1,000,000 ＋ 251 × 0.24 ÷ 1,000,000）＝ 1.2264米ドル／月

推論だけなら約1.23米ドルとなる。無料枠やクレジットは差し引いていない。1回の質問を基にした試算なので、会話履歴を送る場合や回答が長くなる場合は増える。Lambda・API Gateway・CloudFront・S3・CloudWatch Logs・Cognito等の料金はこの金額に含めておらず、アプリ全体の月額とは異なる。

料金の参照：[Amazon Bedrock料金](https://aws.amazon.com/bedrock/pricing/)、[AWSのNova Lite紹介資料（価格記載）](https://d1.awsstatic.com/onedam/marketing-channels/website/aws/en_US/events/approved/reinvent-2025/reinvent/2024/slides/aim/AIM398-NEW_Practical-generative-AI-using-Amazon-Nova.pdf)。試算日：2026年12月7日。

### 確認したこと

AIツールはローカル環境の準備、コードの変更と復元、コマンドの確認、planとログの読み取り、費用計算、解答の整理に使った。AWSへのログイン、plan・applyの実行、画面での質問、未認証APIの確認は手元で行った。

PowerShellではTerraformの引数を引用符で囲む必要があった。画面で回答が返るだけでなく、認証なしのアクセスが拒否されることや、使用モデル・トークン数をログで確認するところまでが動作確認だと分かった。

### 実装の記録

simplechat/lambda/index.pyのmaxTokensだけを512から128に変更した。出力を減らすと、3つの注意点を最後まで答えられるか確認するため。同じ質問を送り、両方とも入力は18トークンだった。

planはPlan: 0 to add, 1 to change, 0 to destroy.で、Lambdaのsource_code_hashが更新された。applyも0 added, 1 changed, 0 destroyed.となった。

| 項目 | 変更前（上限512） | 変更後（上限128） | 切り戻し後（上限512） |
|---|---|---|---|
| 入力トークン | 18 | 18 | 18 |
| 出力トークン | 251 | 128 | 421 |
| 終了理由 | end_turn | max_tokens | end_turn |
| Lambda実行時間 | 4271.14ms | 2841.54ms | 4600.72ms |
| 課金対象時間 | 4616ms | 3181ms | 4955ms |
| 初回起動時間 | 344.61ms | 338.82ms | 353.59ms |
| 回答 | 注意点を3つ回答 | 2つ目の説明中に終了 | 3つの項目とまとめまで回答 |

変更後は「2. モデルの透明性と説明可能性」の説明が「生」で途切れた。ログの終了理由もmax_tokensだったので、上限による打ち切りと確認できた。出力は減ったが、短くまとまった回答にはならなかった。実行時間も短かったものの、それぞれ1回の計測なので、速度の改善とは断定できない。初回起動時間と課金対象時間も分けて記録した。

元に戻すため、maxTokensを512へ戻してplanを作成した。Lambdaのsource_code_hashが元の値に戻る差分で、Plan: 0 to add, 1 to change, 0 to destroy.だった。切り戻し後に同じ質問を送り、2026年12月7日02:18 UTCのログでNova Lite、入力18・出力421トークン、終了理由end_turnを確認した。画面でも3つの項目とまとめまで回答された。

同じ設定に戻しても、最初の251トークンと同じ回答にはならなかった。temperatureは0.7のままなので、設定変更の効果と生成ごとのばらつきは分けて考える必要がある。

最後にterraform planを実行し、No changes. Your infrastructure matches the configuration.となることを確認した。

## 片付け

未実施。アプリとstate用のS3バケットが残っている。片付けの予定時期は未定。
