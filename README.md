# Jtas — ホテル清掃優先度管理システム

清掃スタッフが「次にどの部屋を清掃すべきか」を優先度スコアで可視化するモバイルファーストの Web アプリです。

---

## 技術スタック

| 区分 | 技術 |
|---|---|
| フロントエンド | Next.js 14 / TypeScript / Tailwind CSS |
| バックエンド | FastAPI / SQLAlchemy / Pydantic v2 |
| DB | SQLite |
| パッケージ管理 (FE) | pnpm 8 |
| パッケージ管理 (BE) | pip + venv (Python 3.8) |
| Lint (FE) | Biome |
| Lint (BE) | Ruff |
| テスト (FE) | Vitest + Testing Library |
| テスト (BE) | pytest + pytest-cov |

---

## ディレクトリ構成

```
pdm-prototype/
├── Makefile                         # 全操作の入口
├── backend/
│   ├── pyproject.toml               # Ruff / pytest 設定
│   ├── requirements.txt
│   ├── seeds.py                     # シードデータ投入
│   ├── app/
│   │   ├── main.py                  # FastAPI アプリ・CORS 設定
│   │   ├── models.py                # SQLAlchemy モデル
│   │   ├── schemas.py               # Pydantic スキーマ
│   │   ├── database.py              # DB 接続
│   │   ├── routers/rooms.py         # API エンドポイント
│   │   └── services/priority.py    # 優先度スコア計算
│   └── tests/
│       └── test_priority.py
└── frontend/
    ├── package.json
    ├── biome.json                   # Biome 設定
    ├── vitest.config.ts
    ├── app/
    │   ├── page.tsx                 # ダッシュボード画面
    │   └── layout.tsx
    ├── components/
    │   ├── RoomCard.tsx             # 部屋カード
    │   └── StatusBadge.tsx          # ステータスバッジ
    ├── lib/api.ts                   # API クライアント
    ├── types/room.ts                # 型定義
    └── __tests__/
        └── StatusBadge.test.tsx
```

---

## セットアップ

```bash
# 依存パッケージをまとめてインストール
make install

# シードデータ投入 (初回のみ)
make seed
```

---

## 起動

```bash
# フロント・バック同時起動
make dev
```

| サービス | URL |
|---|---|
| フロントエンド | http://localhost:3000 |
| バックエンド API | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |

> port 3000 が使用中の場合、フロントは 3001 で起動します。

---

## API 仕様

### エンドポイント一覧

| Method | Path | 説明 |
|---|---|---|
| `GET` | `/health` | 起動確認 |
| `GET` | `/api/rooms` | 全部屋一覧（優先度降順）|
| `GET` | `/api/rooms?floor=1&status=vacant` | フィルタリング |
| `GET` | `/api/rooms/top?n=3` | 優先 TOP N 室 |
| `POST` | `/api/rooms` | 部屋作成 |
| `PATCH` | `/api/rooms/{id}` | ステータス等更新 |

### ステータス

| 値 | 表示名 | 優先度計算 |
|---|---|---|
| `vacant` | 空室 | 対象 |
| `occupied` | 在室 | 対象 |
| `cleaning` | 清掃中 | 0 固定 |
| `inspected` | 点検済 | 0 固定 |
| `out_of_order` | 使用不可 | 0 固定 |

---

## 優先度スコア計算ロジック

`app/services/priority.py` で計算されます。リクエストのたびに再計算され、DB には結果のみ保存されます。

| 条件 | 加点 |
|---|---|
| VIP 客 (`is_vip = true`) | +100 |
| 空室 (`status = "vacant"`) | +50 |
| チェックアウト時刻が 11:00 以前 | +30 |
| チェックアウト時刻が現在時刻より過去 | +10 |
| 連泊でない (`is_stay = false`) | +20 |
| 階数ペナルティ | −2 × (階数 − 1) |

**例:** VIP・空室・アウト・1F = 100 + 50 + 20 + 0 = **170 点**

---

## フロントエンド画面

### ダッシュボード

- **優先 TOP3 タブ**: 今すぐ清掃が必要な上位3部屋
- **全部屋一覧タブ**: 全部屋を優先度順で表示
- **更新ボタン**: 手動でデータを再取得

### RoomCard アクション

| 現在のステータス | ボタン | 遷移後 |
|---|---|---|
| 空室 | 清掃開始 (青) | → 清掃中 |
| 清掃中 | 完了 (緑) | → 点検済 |

ボタン押下後は画面全体を自動再取得します。

---

## 開発コマンド

```bash
make dev            # フロント + バック同時起動
make test           # 全テスト実行
make test-backend   # バックエンドのみ (カバレッジ付き)
make test-frontend  # フロントエンドのみ
make lint           # 全 lint チェック
make lint-fix       # lint 自動修正
make seed           # シードデータ投入
make install        # 依存パッケージ全インストール
make setup-hooks    # pre-commit git hooks をセットアップ (初回のみ)
```

---

## シードデータ (10部屋)

| 部屋 | 階 | タイプ | ステータス | VIP | 連泊 |
|---|---|---|---|---|---|
| 101 | 1 | single | vacant | ✓ | — |
| 102 | 1 | double | vacant | — | — |
| 103 | 1 | single | occupied | — | ✓ |
| 201 | 2 | double | vacant | — | — |
| 202 | 2 | suite | vacant | ✓ | — |
| 203 | 2 | single | cleaning | — | — |
| 301 | 3 | single | vacant | — | — |
| 302 | 3 | double | inspected | — | — |
| 303 | 3 | suite | out_of_order | — | — |
| 401 | 4 | suite | vacant | ✓ | — |

---

## 環境変数

### バックエンド (`backend/.env`)

```env
DATABASE_URL=sqlite:///./jtas.db
ANTHROPIC_API_KEY=sk-ant-...   # AIチャット機能に必要
```

### フロントエンド (`frontend/.env.local`)

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

> 未設定の場合は `http://localhost:8000` がデフォルト値として使われます。
