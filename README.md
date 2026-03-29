# django-monorepo-sample

2つのDjangoプロジェクト（webapp / admin_panel）が **共通のユーザーテーブルを共有** するモノレポ構成のサンプルです。

---

## ディレクトリ構成

```
django-monorepo-sample/
│
├── packages/
│   └── shared_models/              ← 共通モデルパッケージ（※後述）
│       ├── pyproject.toml          ← pip がパッケージとして認識するための設定
│       └── shared_models/          ← Python パッケージ本体
│           ├── __init__.py
│           ├── apps.py
│           ├── models/
│           │   ├── __init__.py
│           │   └── user.py         ← SharedUser モデル
│           └── migrations/
│
├── webapp/                         ← メインアプリ（Djangoプロジェクト）
│   ├── config/settings.py
│   ├── webapp_app/
│   ├── manage.py
│   ├── requirements.txt
│   └── venv/                       ← webapp 専用の仮想環境
│
├── admin_panel/                    ← 管理画面（Djangoプロジェクト）
│   ├── config/settings.py
│   ├── admin_app/
│   ├── manage.py
│   ├── requirements.txt
│   └── venv/                       ← admin_panel 専用の仮想環境
│
├── docker-compose.dev.yml          ← 開発用DB（PostgreSQL）
└── README.md
```

---

## shared_models とは？

`shared_models` は、webapp と admin_panel の **両方から参照される共通のDjangoモデル** を管理するPythonパッケージです。

### なぜ必要か？

webapp と admin_panel は別々の Django プロジェクト（`manage.py` と `settings.py` が別々）です。
通常、Djangoアプリ間でモデルを共有するには同じプロジェクト内にいる必要がありますが、
プロジェクトが分かれているため、**共通モデルを独立したPythonパッケージにして `pip install` する** という方法を取っています。

### 仕組み

```
pip install -e ../packages/shared_models
```

これにより、Python が `import shared_models` を認識できるようになります。

### `-e`（editable）とは何か？

`-e` を付けるかどうかで、pip の動作が大きく変わります。

**`-e` なし（通常インストール）の場合:**

```bash
pip install ../packages/shared_models
```

パッケージのファイルが `venv/lib/python3.10/site-packages/shared_models/` に **コピー** されます。

```
packages/shared_models/shared_models/models/user.py  ← 元のファイル
venv/lib/site-packages/shared_models/models/user.py  ← コピー（Python はこちらを読む）
```

元のファイルを編集しても、Python が読んでいるのはコピーの方なので **変更が反映されません**。
反映するには `pip install ../packages/shared_models` をもう一度実行する必要があります。

**`-e` あり（editable インストール）の場合:**

```bash
pip install -e ../packages/shared_models
```

ファイルはコピーされず、「`shared_models` は `packages/shared_models/shared_models/` にあるよ」という **パスの参照だけ** が登録されます。

```
packages/shared_models/shared_models/models/user.py  ← Python がこれを直接読む
venv/lib/site-packages/ にはパスの参照情報だけ
```

元のファイルを編集すると、次にPythonがそのファイルを読み込むときに編集後の内容が使われます。
`pip install` し直す必要がありません。

**具体例:** SharedUser に `address` フィールドを追加した場合

```python
# packages/shared_models/shared_models/models/user.py に追加
address = models.TextField(blank=True, default='', verbose_name='住所')
```

- `-e` ありの場合: ファイルを保存するだけでOK。Django の `runserver` がファイル変更を検知して自動リロードしてくれます。
- `-e` なしの場合: `pip install ../packages/shared_models` を再実行しないと反映されません。

**このプロジェクトでは `-e` を使っています。** shared_models のコードを変更したら、`pip install` し直す必要はありません。ただし、マイグレーション（`makemigrations` / `migrate`）は別途必要です。

### ディレクトリが二重に見える理由

```
packages/shared_models/          ← pip が読む場所（pyproject.toml がここ）
└── shared_models/               ← Python が import する場所（__init__.py がここ）
```

- 外側の `shared_models/` はリポジトリ上のディレクトリ名（pip のパッケージルート）
- 内側の `shared_models/` がPythonのパッケージ（`import shared_models` の対象）

これはPythonパッケージの標準的な構成です。**pyproject.toml とPythonコード（__init__.py）は同じ階層に並びません。**

### マイグレーションファイルの保存先

`shared_models` のマイグレーションは **パッケージの中** に生成されます。

```
packages/shared_models/shared_models/migrations/
├── __init__.py
└── 0001_initial.py    ← makemigrations で自動生成
```

Django は `pip install` されたパッケージのパスを基準に、その中の `migrations/` にファイルを書き込みます。

### shared_models を変更するとき

shared_models のモデル（例: SharedUser にフィールド追加）を変更した場合:

1. `packages/shared_models/shared_models/models/user.py` を編集
2. **webapp 側で** マイグレーション生成: `cd webapp && python manage.py makemigrations shared_models`
3. マイグレーション実行: `python manage.py migrate`
4. admin_panel 側ではコード変更は `pip install` し直さなくても反映されている（`-e` インストールのため）。マイグレーションの適用（`python manage.py migrate`）だけ行えばOK

**マイグレーション生成は必ず webapp 側で行うルール** とすることで、重複を防ぎます。

---

## セットアップ手順

### 前提条件

- Python 3.10 以上
- Docker / Docker Compose（PostgreSQL用）

### 1. DB を起動する

```bash
docker compose -f docker-compose.dev.yml up -d
```

`localhost:5432` に PostgreSQL が起動します。PostgreSQL のローカルインストールは不要です。

DB を止めたいとき:
```bash
docker compose -f docker-compose.dev.yml down
```

データも消してリセットしたいとき:
```bash
docker compose -f docker-compose.dev.yml down -v
```

### 2. webapp のセットアップ

```bash
cd webapp

# 仮想環境を作成 & 有効化
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 依存パッケージをインストール
pip install --upgrade pip setuptools
pip install -r requirements.txt

# shared_models をインストール（editable モード）
pip install -e ../packages/shared_models

# マイグレーション生成 & 実行
python manage.py makemigrations shared_models
python manage.py makemigrations webapp_app
python manage.py migrate

# 開発サーバー起動
python manage.py runserver 8001
```

→ http://localhost:8001/users/ でアクセス

### 3. admin_panel のセットアップ

**別のターミナル** を開いて実行してください。

```bash
cd admin_panel

# 仮想環境を作成 & 有効化（webapp とは別の venv）
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 依存パッケージをインストール
pip install --upgrade pip setuptools
pip install -r requirements.txt

# shared_models をインストール（editable モード）
pip install -e ../packages/shared_models

# マイグレーション生成 & 実行
# ※ shared_models のマイグレーションは webapp 側で作成済みなので、ここでは admin_app のみ
python manage.py makemigrations admin_app
python manage.py migrate

# 開発サーバー起動
python manage.py runserver 8002
```

→ http://localhost:8002/users/ でアクセス

### 4. 動作確認

1. http://localhost:8001/users/create/ でユーザーを登録
2. http://localhost:8002/users/ にアクセス → 同じユーザーが表示される
3. 管理画面でユーザーを編集すると、webapp 側にも即座に反映される

---

## 各アプリの開発者向けガイド

### webapp 担当者

```bash
cd webapp
source venv/bin/activate

# 開発サーバー起動
python manage.py runserver 8001

# webapp 固有のライブラリを追加したい場合
pip install django-filter       # 例
pip freeze > requirements.txt   # requirements.txt を更新してコミット

# webapp_app にモデルを追加・変更した場合
python manage.py makemigrations webapp_app
python manage.py migrate

# shared_models にフィールドを追加した場合（※事前にチーム合意を取ること）
# 1. packages/shared_models/shared_models/models/user.py を編集
# 2. マイグレーション生成
python manage.py makemigrations shared_models
python manage.py migrate
# 3. 生成されたマイグレーションファイル（packages/shared_models/shared_models/migrations/）をコミット
```

### admin_panel 担当者

```bash
cd admin_panel
source venv/bin/activate

# 開発サーバー起動
python manage.py runserver 8002

# admin_panel 固有のライブラリを追加したい場合
pip install django-import-export  # 例
pip freeze > requirements.txt     # requirements.txt を更新してコミット

# admin_app にモデルを追加・変更した場合
python manage.py makemigrations admin_app
python manage.py migrate

# shared_models が更新された場合（webapp担当者がマイグレーション生成済み）
# -e インストールなので、packages/shared_models/ のコード変更は pip install し直さなくても反映されている
# git pull で最新コードを取得した後、マイグレーションの適用だけ行う
python manage.py migrate
```

### ライブラリ管理のポイント

各アプリは **独自の venv** を持っているため、ライブラリは独立に管理できます。

```
webapp/venv/        ← webapp の依存（例: django-filter を追加しても admin_panel に影響しない）
admin_panel/venv/   ← admin_panel の依存（例: django-import-export を追加しても webapp に影響しない）
```

唯一の共通依存は `shared_models` パッケージで、これは両方の venv にインストールされます。

---

## マイグレーション管理ルール

| マイグレーション | 生成する人 | 実行する人 |
|---|---|---|
| `shared_models` | webapp 担当者のみ | 両方 |
| `webapp_app` | webapp 担当者 | webapp 担当者 |
| `admin_app` | admin_panel 担当者 | admin_panel 担当者 |

### なぜ shared_models の makemigrations は1箇所に固定するのか？

**結論: 複数箇所で `makemigrations shared_models` を実行すると、マイグレーションファイルの番号が衝突してエラーになります。**

具体例で説明します。

SharedUser に、webapp担当者が `address` を、admin_panel担当者が `birthday` を同時期に追加したいとします。

```bash
# webapp担当者（ブランチAで作業）
cd webapp
python manage.py makemigrations shared_models
# → 0002_shareduser_address.py が生成される

# admin_panel担当者（ブランチBで作業）
cd admin_panel
python manage.py makemigrations shared_models
# → 0002_shareduser_birthday.py が生成される（同じ番号!）
```

両方のブランチを main にマージすると、以下の状態になります。

```
packages/shared_models/shared_models/migrations/
├── 0001_initial.py
├── 0002_shareduser_address.py      ← ブランチAで生成
└── 0002_shareduser_birthday.py     ← ブランチBで生成（番号が衝突！）
```

この状態で `migrate` を実行すると Django がエラーを出します。

```
CommandError: Conflicting migrations detected;
multiple leaf nodes in the migration graph:
(0002_shareduser_address, 0002_shareduser_birthday in shared_models).
```

修正するには `makemigrations --merge` でマージ用マイグレーションを作る必要があり、手間がかかります。

### 正しい運用フロー

```
webapp担当者:
  ✅ shared_models のモデル変更
  ✅ makemigrations shared_models
  ✅ makemigrations webapp_app

admin_panel担当者:
  ✅ makemigrations admin_app
  ✅ migrate（webapp側で作られたマイグレーションが適用される）
  ❌ makemigrations shared_models（やらない！）
```

admin_panel担当者が shared_models にフィールドを追加したい場合は、
`models/user.py` を編集してPRを出し、マージ後に webapp担当者が `makemigrations` を実行します。

---

## DB 構成とテーブル命名規則

webapp と admin_panel は **同一のPostgreSQLデータベース** を共有しています。

### テーブル名の決まり方

Django はデフォルトで `アプリ名_モデル名` という命名規則でテーブルを作ります。

```
アプリ名 shared_models + モデル名 SharedUser → shared_models_shareduser
アプリ名 webapp_app    + モデル名 Post       → webapp_app_post
アプリ名 admin_app     + モデル名 Inquiry    → admin_app_inquiry
```

ただし、この命名だとテーブル名が長くなるため、今回は各モデルの `Meta` クラスで `db_table` を明示的に指定しています。

```python
# packages/shared_models/shared_models/models/user.py
class SharedUser(models.Model):
    class Meta:
        db_table = 'shared_user'    # ← デフォルトの shared_models_shareduser ではなくこの名前を使う

# webapp/webapp_app/models.py
class Post(models.Model):
    class Meta:
        db_table = 'webapp_post'    # ← デフォルトの webapp_app_post ではなくこの名前を使う

# admin_panel/admin_app/models.py
class Inquiry(models.Model):
    class Meta:
        db_table = 'admin_inquiry'  # ← デフォルトの admin_app_inquiry ではなくこの名前を使う
```

### 実際のDBテーブル一覧

```
PostgreSQL (monorepo_sample)
│
│  ── 共有テーブル（shared_models で定義、両方が読み書き）──
├── shared_user              ← SharedUser
│
│  ── webapp 固有テーブル ──
├── webapp_post              ← Post（shared_user への外部キーあり）
│
│  ── admin_panel 固有テーブル ──
├── admin_inquiry            ← Inquiry（shared_user への外部キーあり）
│
│  ── Django 内部テーブル ──
├── django_migrations        ← マイグレーション適用状態（両方が共有）
├── auth_user                ← Django 標準の認証ユーザー
└── ...                      ← その他 Django 標準テーブル
```

テーブル名のプレフィックス（`shared_` / `webapp_` / `admin_`）を見るだけで、
どのアプリが管理するテーブルかが分かるようになっています。
`db_table` を指定しない場合はデフォルト命名（`shared_models_shareduser` 等）になりますが、
プレフィックスを短く揃えることで視認性を上げています。

---

## トラブルシューティング

### `ModuleNotFoundError: No module named 'shared_models'`

shared_models がインストールされていません。venv を有効化してからインストールしてください。

```bash
source venv/bin/activate
pip install -e ../packages/shared_models
```

### `RuntimeError: Model class shared_models.models.user.SharedUser doesn't declare an explicit app_label`

`config/settings.py` の `INSTALLED_APPS` に `'shared_models'` が追加されていません。

### DB に接続できない

Docker の PostgreSQL コンテナが起動しているか確認してください。

```bash
docker compose -f docker-compose.dev.yml ps
# "healthy" になっていればOK
```

### マイグレーションが競合した

shared_models のマイグレーションを両方のプロジェクトで生成してしまった場合:

```bash
# 競合したマイグレーションファイルを削除
rm packages/shared_models/shared_models/migrations/0002_*.py

# webapp 側で再生成
cd webapp
python manage.py makemigrations shared_models
```
