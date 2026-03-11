ROOT     := $(CURDIR)
BACKEND  := $(ROOT)/backend
FRONTEND := $(ROOT)/frontend
PYTHON   := $(BACKEND)/venv/bin/python
UVICORN  := $(BACKEND)/venv/bin/uvicorn

.PHONY: dev backend frontend install install-backend install-frontend \
        test test-backend test-frontend lint lint-backend lint-frontend \
        lint-fix seed setup-hooks help

## 両方を同時に起動 (Ctrl+C で両方停止)
dev:
	@echo "Starting backend (port 8000) and frontend (port 3000)..."
	@trap 'kill 0' INT; \
	  (cd $(BACKEND)  && $(UVICORN) app.main:app --reload --port 8000) & \
	  (cd $(FRONTEND) && pnpm dev) & \
	  wait

## バックエンドのみ起動
backend:
	cd $(BACKEND) && $(UVICORN) app.main:app --reload --port 8000

## フロントエンドのみ起動
frontend:
	cd $(FRONTEND) && pnpm dev

## 依存パッケージを全てインストール
install: install-backend install-frontend

## バックエンド依存をインストール (venv が無ければ作成)
install-backend:
	@if [ ! -d "$(BACKEND)/venv" ]; then \
	  echo "Creating venv..."; \
	  python3 -m venv $(BACKEND)/venv; \
	fi
	$(PYTHON) -m pip install --upgrade pip -q
	$(PYTHON) -m pip install -r $(BACKEND)/requirements.txt

## フロントエンド依存をインストール
install-frontend:
	cd $(FRONTEND) && pnpm install --ignore-scripts

## テスト (フロント + バック)
test: test-backend test-frontend

## バックエンドのテストをカバレッジ付きで実行
test-backend:
	cd $(BACKEND) && $(PYTHON) -m pytest tests/ -v

## フロントエンドのテストを実行
test-frontend:
	cd $(FRONTEND) && pnpm test

## Lint (フロント + バック)
lint: lint-backend lint-frontend

## Ruff でバックエンドを lint
lint-backend:
	cd $(BACKEND) && $(BACKEND)/venv/bin/ruff check app/

## Biome でフロントエンドを lint
lint-frontend:
	cd $(FRONTEND) && pnpm lint

## Lint を自動修正 (フロント + バック)
lint-fix:
	cd $(BACKEND) && $(BACKEND)/venv/bin/ruff check app/ --fix
	cd $(FRONTEND) && pnpm lint:fix

## シードデータを投入
seed:
	cd $(BACKEND) && $(PYTHON) seeds.py

## git hooks をセットアップ (初回のみ)
setup-hooks:
	$(BACKEND)/venv/bin/pre-commit install

help:
	@grep -E '^## ' Makefile | sed 's/## //'
