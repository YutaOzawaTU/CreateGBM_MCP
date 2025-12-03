# 日本史3DマップMCPサーバー

日本の歴史的史跡データを提供するModel Context Protocol (MCP)サーバー。

ローカル開発用のPython版とクラウド本番用のCloudflare Workers版を提供。

## 機能

- 都市一覧の取得
- 都市内の史跡一覧取得
- キーワード検索
- 史跡詳細情報の取得

## プロジェクト構成

```
japanese_history_mcp/
├── local/                    # ローカル開発・テスト用
│   ├── server.py            # Python MCP (FastMCP) - ローカルDB版
│   ├── cloud_bridge.py      # Python MCP - CloudflareAPI版（Node.js不要）
│   └── japanese_history.db  # SQLite データベース
├── cloud/                    # クラウド本番用
│   ├── src/index.ts         # Cloudflare Workers MCP
│   ├── wrangler.toml        # Cloudflare設定
│   └── package.json
├── data/
│   ├── sites.json           # マスターデータ
│   └── migrate.py           # データ移行スクリプト
├── requirements.txt         # Python依存関係
└── README.md
```

---

## セットアップ

### 1. データ準備

マスターデータ（`data/sites.json`）から各環境のデータベースを生成：

```bash
# Python環境のセットアップ（初回のみ）
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # macOS/Linux

pip install -r requirements.txt

# データ移行実行
python data/migrate.py
```

これにより以下が生成されます：
- `local/japanese_history.db` (SQLite)
- `cloud/init_d1.sql` (D1用SQL)

---

## ローカル開発（Python版）

### 起動方法

```bash
cd local
python server.py
```

### Claude Desktopでの設定

`claude_desktop_config.json` に追加：

```json
{
  "mcpServers": {
    "japanese_history": {
      "command": "python",
      "args": ["C:\\Users\\YOUR_USERNAME\\Desktop\\japanese_history_mcp\\local\\server.py"],
      "env": {}
    }
  }
}
```

**注意**: パスは絶対パスで指定してください。

---

## クラウドAPI利用（2つの方法）

### 方法1: Python APIブリッジ（推奨・Node.js不要）

**特徴:**
- ✅ Node.js不要（Pythonのみ）
- ✅ 国土交通省MCPサーバーと同じアーキテクチャ
- ✅ 設定がシンプル
- ✅ Cloudflare Workers APIを直接呼び出し

**セットアップ:**

1. **必要な依存関係をインストール**
   ```bash
   pip install httpx
   ```

2. **Claude Desktopの設定**
   ```json
   {
     "mcpServers": {
       "japanese_history_api": {
         "command": "python",
         "args": ["C:\\Users\\YOUR_USERNAME\\Desktop\\japanese_history_mcp\\local\\cloud_bridge.py"]
       }
     }
   }
   ```

**メリット:**
- Python環境だけで完結
- ローカル版と同じ設定形式
- 外部APIとして利用可能

---

### 方法2: Node.jsブリッジ経由（従来の方法）

**特徴:**
- Node.jsブリッジ経由でWorkers APIに接続
- MCP JSON-RPCプロトコルをHTTPに変換

**前提条件:**
- Node.js 18以降

**セットアップ:**

1. **ブリッジファイルを作成**（`workers_bridge/index.js`）

2. **Claude Desktopの設定**
   ```json
   {
     "mcpServers": {
       "japanese_history_cloud": {
         "command": "node",
         "args": [
           "C:\\path\\to\\workers_bridge\\index.js"
         ]
       }
     }
   }
   ```

---

## クラウド本番（Cloudflare Workersデプロイ）

### 前提条件

- Node.js 18以降
- Cloudflareアカウント
- Wrangler CLI

### デプロイ手順

#### 1. D1データベース作成

```bash
cd cloud
npx wrangler d1 create japanese-history-db
```

出力された`database_id`を`wrangler.toml`に設定：

```toml
[[d1_databases]]
binding = "DB"
database_name = "japanese-history-db"
database_id = "YOUR_DATABASE_ID_HERE"
```

#### 2. データベース初期化

```bash
npx wrangler d1 execute japanese-history-db --remote --file=init_d1.sql
```

#### 3. デプロイ

```bash
npm install
npm run deploy
```

デプロイ後、Workers URLが表示されます：
```
https://japanese-history-mcp.YOUR_SUBDOMAIN.workers.dev
```

このURLを上記の「方法1」または「方法2」で利用します。

---

## 開発ワークフロー

### データ更新時

1. `data/sites.json`を編集
2. 移行スクリプトを実行:
   ```bash
   python data/migrate.py
   ```
3. ローカルテスト:
   ```bash
   cd local
   python server.py
   ```
4. クラウドにデプロイ:
   ```bash
   cd cloud
   npx wrangler d1 execute japanese-history-db --file=init_d1.sql
   npm run deploy
   ```

---

## 利用可能なツール

### `list_cities`
登録されている都市の一覧を取得

**パラメータ**: なし

### `list_sites_in_city`
指定都市の史跡一覧を取得

**パラメータ**:
- `city_code` (string): 都市コード（例: "fukuoka"）

### `search_sites`
キーワードで史跡を検索

**パラメータ**:
- `keyword` (string): 検索キーワード

### `get_site_detail`
史跡の詳細情報を取得

**パラメータ**:
- `site_id` (string): 史跡ID

---

## トラブルシューティング

### ローカル版が動かない

- Python 3.8以降がインストールされているか確認
- 仮想環境が有効化されているか確認
- `pip install -r requirements.txt`を実行

### クラウド版が動かない

- `wrangler.toml`の`database_id`が正しいか確認
- D1データベースが初期化されているか確認
- デプロイログでエラーを確認

---

## ライセンス

MIT License

## 貢献

プルリクエスト歓迎！

1. このリポジトリをフォーク
2. フィーチャーブランチを作成
3. 変更をコミット
4. プッシュしてプルリクエストを作成
