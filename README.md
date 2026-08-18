# CG Modeling Agent

BlenderをAIエージェントから操作するためのMVPです。最初のターゲットは、Prasenjit氏のデモに近い「浮遊するMacBook風プロダクトレンダー」です。

このリポジトリは、最初から大きなMCPサーバーを作るのではなく、以下を分けて実装します。

- 制作プラン生成
- Blender Python生成
- Blender実行
- レンダリング出力
- 将来のMCP/LLMループ差し替え

## 使い方

このワークスペースで実行します。

```bash
cd /Users/goudayuuki/Documents/ChatGPT/モデリングエージェント
export PYTHONPATH=src
python3 -m cg_modeling_agent.cli laptop "realistic floating silver laptop product render" --script-out outputs/laptop_scene.py
```

Blenderが入っている場合は、そのまま実行とレンダリングまでできます。

```bash
cd /Users/goudayuuki/Documents/ChatGPT/モデリングエージェント
export PYTHONPATH=src
python3 -m cg_modeling_agent.cli laptop "realistic floating silver laptop product render" --run
```

パッケージとして使う場合:

```bash
python3 -m pip install -e .
cg-agent laptop "realistic floating silver laptop product render" --run
```

## Intel MacでBlenderが落ちる場合

Blender 4.5系のIntel版がMetal/GPU初期化でクラッシュすることがあります。その場合はBlender 3.6 LTS Intel版を使ってください。

```bash
/Applications/Blender.app/Contents/MacOS/Blender --version
```

複数バージョンを置く場合は、明示的にBlenderの実行ファイルを指定できます。

```bash
export PYTHONPATH=src
python3 -m cg_modeling_agent.cli laptop "realistic floating silver laptop product render" --run --blender "/Applications/Blender 3.6.app/Contents/MacOS/Blender"
```

出力先の既定値:

- Blender Python: `outputs/laptop_scene.py`
- レンダー画像: `outputs/laptop_render.png`
- Blenderファイル: `outputs/laptop_scene.blend`

## 目標アーキテクチャ

```text
User prompt
  -> CG Modeling Agent
  -> plan
  -> Blender Python / MCP tools
  -> Blender
  -> viewport screenshot / render
  -> critique
  -> revision
  -> export
```

今のMVPでは、LLMに任せる前に安定した制作テンプレートを持たせています。これにより、最初の成功ケースを短時間で再現できます。

## パラメータ制御

ラップトップ生成は `LaptopSpec` に分離してあり、主要な見た目をCLIから変更できます。

```bash
cd /Users/goudayuuki/Documents/ChatGPT/モデリングエージェント
export PYTHONPATH=src
python3 -m cg_modeling_agent.cli laptop "black laptop product render" \
  --body-color black \
  --key-color white \
  --background-color dark \
  --body-size 3.6,2.4,0.18 \
  --lid-angle 34 \
  --camera-location 2.8,-4.2,2.0 \
  --camera-lens 55 \
  --resolution 1200x800 \
  --samples 48 \
  --script-out outputs/laptop_scene.py
```

現在外から制御できる項目:

- `--auto`: プロンプトから `LaptopSpec` をルールベース推定
- `--body-color`: `silver`, `space-gray`, `black`
- `--key-color`: `black`, `white`, `gray`
- `--background-color`: `warm-gray`, `light`, `dark`
- `--body-size`: 本体サイズ `width,depth,thickness`
- `--lid-angle`: ディスプレイの開き方向の傾き
- `--camera-location`: カメラ位置 `x,y,z`
- `--camera-lens`: レンズ長
- `--resolution`: レンダー解像度
- `--samples`: Cyclesサンプル数

`--auto` を使うと、プロンプト内のキーワードから `LaptopSpec` を推定します。

```bash
cd /Users/goudayuuki/Documents/ChatGPT/モデリングエージェント
export PYTHONPATH=src
python3 -m cg_modeling_agent.cli laptop "黒いゲーミングノートを暗い背景で白いキーにして、寄りで高品質" \
  --auto \
  --run
```

明示CLI引数は `--auto` の推定結果を上書きします。

```bash
python3 -m cg_modeling_agent.cli laptop "黒いゲーミングノートを暗い背景で白いキーにして" \
  --auto \
  --key-color gray
```

この段階では、AIに自由なBlender Pythonを書かせるのではなく、AIやCLIが安全に触れるパラメータを外へ出しています。次の段階では、LLM plannerと、レンダー画像を見てspecを修正するループを追加します。

## Blender MCPと接続する場合

既存のBlender MCPを使う場合は、このリポジトリで生成した `outputs/laptop_scene.py` の内容を、MCPの `execute_blender_code` 相当のツールで実行します。

将来的には以下を追加します。

- MCP client adapter
- スクリーンショット取得
- 画像批評プロンプト
- 修正ループ
- GLB/FBXエクスポート
- 制限付き安全ツールセット

## セキュリティ

Blender Pythonは任意コード実行です。信頼できないコードをBlenderで実行しないでください。商用化する場合は、自由なPython実行ではなく、`create_box`、`add_bevel`、`set_camera` のような制限付き操作に落とす設計が必要です。
