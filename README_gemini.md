# SuperClaude プロンプト for gemini-cli

このドキュメントは、`SuperClaude_Framework` に含まれるプロンプト群を `gemini-cli` で利用するための手順を説明します。

## 概要

このリポジトリの主な目的は `claudeCode` というCLIツールを拡張することですが、この度 `gemini-cli` でも同様の機能を利用できるように対応しました。

`SuperClaude` のプロンプト（`.md` ファイル）を `gemini-cli` が認識できる拡張機能の形式（`.toml` ファイルなど）に変換するスクリプトを提供します。

## 成果物

この対応により、以下の2つの主要な成果物が作成されました。

1.  **`convert_to_gemini.py`**:
    `SuperClaude` のプロンプト一式を `gemini-cli` 拡張機能形式に変換するPythonスクリプトです。

2.  **`gemini_cli_extension/`**:
    上記スクリプトによって生成された、`gemini-cli` ですぐに利用可能な拡張機能ディレクトリです。これには、変換済みの全コマンド（`.toml`）、コンテキストファイル（`GEMINI.md`）、設定ファイル（`gemini-extension.json`）が含まれています。

## 利用手順

### 1. 生成済み拡張機能のインストール

最も簡単な方法は、既に生成されている拡張機能ディレクトリを `gemini-cli` にインストールすることです。

以下のコマンドをターミナルで実行してください。

```bash
gemini extensions install --path ./gemini_cli_extension
```

インストール後、`/help` コマンドなどで `[superclaude-for-gemini]` というプレフィックスがついたカスタムコマンド（例: `/analyze`）が利用可能になっていることを確認できます。

### 2. 変換スクリプトの手動実行（オプション）

もし `SuperClaude` の元のプロンプト（`.md` ファイル）に変更を加え、再度 `gemini-cli` 拡張機能を生成したい場合は、以下のコマンドを実行します。

```bash
python3 convert_to_gemini.py
```

このコマンドは、既存の `gemini_cli_extension/` ディレクトリを削除し、現在のプロンプトの状態に基づいて再生成します。

## 警告について

ユーザーの要望に基づき、`gemini-cli` で実行されるすべての変換済みコマンドのプロンプトの先頭には、以下の警告メッセージが挿入されています。

> `[WARNING] This command was automatically converted from a claudeCode prompt. It may not function perfectly with gemini-cli. The original command was /sc:{コマンド名}.`

これにより、これらのコマンドが元々は `claudeCode` 向けに設計されたものであることが常に示されます。

---
以上で、`gemini-cli` への対応は完了です。
