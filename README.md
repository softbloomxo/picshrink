<div align="center">

# PicShrink

**フォルダ内の画像を、指定サイズ以下へまとめて圧縮するシンプルなPython CLI**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pillow](https://img.shields.io/badge/Pillow-10%2B-8A2BE2?style=for-the-badge)
![Platform](https://img.shields.io/badge/Windows%20%7C%20macOS%20%7C%20Linux-555555?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-22A699?style=for-the-badge)

</div>

## 特徴

- 既定で **0.99 MB（990,000 bytes）以下** に圧縮
- 可能な限り高い画質を維持
- 収まらない場合だけ解像度を少しずつ縮小
- 元画像を変更せず `compressed` フォルダへ保存
- JPEG / PNG / WebP / BMP / TIFFに対応

## インストール

Python 3.10以降が必要です。

```bash
python -m pip install -r requirements.txt
```

## 使い方

```bash
python picshrink.py "画像フォルダ"
```

### 上限サイズを変更

```bash
python picshrink.py "画像フォルダ" --max-mb 1.5
```

### 出力先を指定

```bash
python picshrink.py "画像フォルダ" --output "出力フォルダ"
```

### サブフォルダも処理

```bash
python picshrink.py "画像フォルダ" --recursive
```

### ヘルプを表示

```bash
python picshrink.py --help
```

## 対応形式

| 入力 | 出力 |
|:---:|:---:|
| JPEG | JPEG |
| PNG | PNG |
| WebP | WebP |
| BMP / TIFF | JPEG |

上限以下の画像は再圧縮せず、そのままコピーします。BMPとTIFFは `image.bmp.jpg` のような名前でJPEGとして保存されます。

> **注意:** アニメーションGIFには対応していません。透過画像をJPEGへ変換した場合は白い背景が付きます。

## ライセンス

MIT License
