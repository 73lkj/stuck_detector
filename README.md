# stuck_detector
![test](https://github.com/73lkj/stuck_detector/actions/workflows/test.yml/badge.svg)

本パッケージはロボットが「進め」と指令しているのに進んでいない状態(スタック)を検出する。 `/cmd_vel` の指令と `/odom` の位置を比べ、結果を `/stuck` に出すことで判定する。本パッケージを使用することで、段差や壁、車輪の空転に早く気づける。`/stuck` を使って後退などの対処につなげられる。

## ノード

### stuck_detector
`/cmd_vel` と `/odom` を受け取っている。3秒ごとに「進むはずの距離」と「実際に進んだ距離」を比べ、判定結果を `/stuck` に出している。

| 種類 | トピック名 | メッセージ型 | 内容 |
|---|---|---|---|
| Subscribe | `/cmd_vel` | `geometry_msgs/msg/Twist` | ロボットへの速度指令 |
| Subscribe | `/odom` | `nav_msgs/msg/Odometry` | ロボットの現在位置 |
| Publish | `/stuck` | `std_msgs/msg/Bool` | スタックしていれば `true` |

判定条件はパラメータで変更できる。

| パラメータ | 型 | 初期値 | 内容 |
|---|---|---|---|
| `check_period` | double | 3.0 | 判定の間隔 [s] |
| `min_speed` | double | 0.05 | これ未満の速度指令では判定しない [m/s] |
| `stuck_ratio` | double | 0.2 | 進むはずの距離に対してこの割合未満しか進まないならスタックとみなす |

```
$ ros2 run stuck_detector stuck_detector --ros-args -p check_period:=5.0
```

## 使い方
ノードを起動。

```
$ ros2 run stuck_detector stuck_detector
```

別のターミナル(ターミナル2)で `/stuck` を表示。

```
$ ros2 topic echo /stuck
```

実機がない場合は、他の別のターミナルを開いて、動いていない位置と前進の指令を流すと動作確認できる。

ターミナル3
```
$ ros2 topic pub /odom nav_msgs/msg/Odometry "{pose: {pose: {position: {x: 0.0}}}}"
```

ターミナル4
```
$ ros2 topic pub /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.5}}"
```

約3秒後に、次のような警告が出て、`/stuck` が `true` になる。

```
[WARN] [...] [stuck_detector]: stuck: moved 0.00 m in 3.0 s
```

## 必要なソフトウェア

- ROS 2 Jazzy

## テスト環境

- Ubuntu 24.04 LTS

## ライセンス

- このソフトウェアパッケージは、3条項BSDライセンスの下、再頒布および使用が許可されます。
- test/ ディレクトリの test_copyright.py、test_flake8.py、test_pep257.py は、Open Source Robotics Foundation が Apache License 2.0 で公開しているものを利用しています。
- このパッケージのコードは、下記のスライド（CC BY-SA 4.0 by Taro Suzuki）のものを、本人の許可を得て自身の著作としたものです。
    - https://github.com/tarolab-cit/lectures/tree/main/robosys2026
- © 2026 Nanami Ishikawa
