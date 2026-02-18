# 実行環境
- Ubuntu 22.04 LTS

## セットアップ
`uv` のインストール:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

依存関係のインストール:
```bash
uv sync --frozen
```

csvの配置
`./csv`以下には，rosnodeによって生成されたcsvファイルを配置してください．

```
csv
├── 005
│   ├── abs_ekf.csv
│   ├── cyclist_gt.csv
│   ├── ego_ekf.csv
│   ├── rel_ekf.csv
│   └── vehicle_gt.csv
├── 006
│   ├── abs_ekf.csv
│   ├── cyclist_gt.csv
│   ├── ego_ekf.csv
│   ├── rel_ekf.csv
│   └── vehicle_gt.csv
├── 008
│   ├── abs_ekf.csv
│   ├── cyclist_gt.csv
│   ├── ego_ekf.csv
│   ├── rel_ekf.csv
│   └── vehicle_gt.csv
├── 009
│   ├── abs_ekf.csv
│   ├── cyclist_gt.csv
│   ├── ego_ekf.csv
│   ├── rel_ekf.csv
│   └── vehicle_gt.csv
└── 011
    ├── abs_ekf.csv
    ├── cyclist_gt.csv
    ├── ego_ekf.csv
    ├── rel_ekf.csv
    └── vehicle_gt.csv
```

## 図の生成
### Fig.4-20 用 (`idx=011`)
```bash
bash ./scripts/fig4-20.sh
```

### Fig.4-21 用 (`011` 以外の数値ID)
```bash
bash ./scripts/fig4-21.sh
```

## 出力先
- 中間生成物: `results/<idx>/abs_ekf_xy_series.png`
- Fig.4-20: `figs/4-20/011_abs_ekf_xy_series.png`
- Fig.4-21: `figs/4-21/*_abs_ekf_xy_series.png`
