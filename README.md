# Shadowing Maker

レベル別の英文と音声をその場で生成できるシャドウイング練習アプリです。英検の級やTOEICスコア、文字数、ジャンルを指定すると、その条件に合わせた英文と読み上げ音声を作成します。

## 主な機能
- 英検級・TOEICスコア・自由入力によるレベル指定
- 文字量（少なめ/普通/多め）やジャンル、文体の選択
- 生成された英文、和訳サマリー、語彙リスト、シャドウイングのコツを表示
- OpenAI Text-to-Speech を利用した音声の再生とダウンロード

## セットアップ
1. 依存パッケージをインストールします。
   ```bash
   pip install -r requirements.txt
   ```
2. OpenAI の API キーを環境変数に設定するか、アプリ上で入力します。
   ```bash
   export OPENAI_API_KEY="your-key"
   ```

## 使い方
1. Streamlit アプリを起動します。
   ```bash
   streamlit run app.py
   ```
2. サイドバーで英語レベル、ジャンル、文字量、音声の声質などを選択します。
3. 「英文と音声を生成」ボタンをクリックすると、条件に合う英文と読み上げ音声が表示されます。
4. 再生ボタンで音声を聴き、必要であればダウンロードしてください。

## 補足
- OpenAI API の利用料金が発生します。無料枠や課金状況に注意してください。
- 音声生成には `gpt-4o-mini-tts` モデルを使用しています。利用可能なモデルは OpenAI の最新情報を参照してください。

## 公開 URL の作成方法
アプリをブラウザからいつでも利用できるようにする場合は、Streamlit Community Cloud などのホスティングサービスを利用するのが簡単です。以下は Streamlit Community Cloud を使って公開リンクを作る手順です。

1. [Streamlit Community Cloud](https://streamlit.io/cloud) に GitHub アカウントでサインインします。
2. 「Deploy an app」をクリックし、このリポジトリを選択するか、GitHub URL（例：`https://github.com/<your-account>/shadowing-maker`）を入力します。
3. ブランチ（例：`main`）とアプリのエントリーポイント（`app.py`）を指定します。
4. 「Advanced settings」で OpenAI API キーを `OPENAI_API_KEY` としてシークレットに登録します。
5. 「Deploy」を押すとビルドが始まり、数分後にアプリが公開されます。完了すると `https://<your-app-name>.streamlit.app/` のような URL が発行され、ブラウザから動作を確認できます。

カスタムドメインが必要な場合や他のクラウド環境で動かしたい場合は、`streamlit run app.py --server.port <port>` の形式でアプリを起動し、FastAPI や Nginx を使って公開用の URL にリバースプロキシするといった構成も可能です。
