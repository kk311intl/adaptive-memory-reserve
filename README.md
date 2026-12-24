# Adaptive Memory Reserve · v1.0.1

[中文](#中文) / [日本語](#日本語) / [English](#english)

## 中文

把 Linux 主機的記憶體用量維持在指定比例，其他程式需要記憶體時自動退讓。

不熟悉程式時，可把儲存庫連結和以下提示詞交給能讀檔、執行指令的 AI：

> 請先讀這個儲存庫的 README、adaptive_memory_reserve.py 和 adaptive-memory-reserve.service，再帶我在自己的 Linux 主機上安裝。它是一個用 Python 寫的 systemd 服務，會佔用閒置記憶體，讓整機用量維持在指定比例。我不會寫程式，請解釋每個命令和預期結果，只問尚缺的主機登入方式與想要的比例。先看主機總記憶體和現有服務的用量，依此調整 MemoryHigh、MemoryMax 與 HEADROOM_MIB，不要讓其他服務缺記憶體；未經我同意，不要重啟或修改其他服務。沿用現有程式，不要重寫。最後檢查服務狀態與日誌，並說明怎麼調整、更新和移除。

Oracle Cloud Always Free 的執行個體，若 7 天內 CPU（P95）、網路與記憶體（A1 機型）使用率都低於 20%，可能被判定為閒置而回收。這支程式把記憶體用量撐到 `TARGET_RATIO`，讓閒置的 A1 不會因此符合條件。判定方式以 Oracle 官方說明為準。

- 用量低於目標時，每輪佔用一塊記憶體；高於目標時，每輪釋放一塊。
- 可用記憶體不超過 `HEADROOM_MIB` 時不再佔用。
- 記憶體不足時最先被系統結束，5 秒後重新啟動並逐步佔回。

### 安裝

需要 Linux、Python 3、systemd 與 root 權限；只用標準函式庫。範例 unit 的 `MemoryHigh=6G`、`MemoryMax=7G` 是這個服務自己的上限，請先依主機記憶體調整。

```sh
git clone https://github.com/kk311intl/adaptive-memory-reserve.git
cd adaptive-memory-reserve
sudo install -D -m 755 adaptive_memory_reserve.py /opt/adaptive-memory-reserve/adaptive_memory_reserve.py
sudo install -m 644 adaptive-memory-reserve.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now adaptive-memory-reserve
journalctl -u adaptive-memory-reserve -n 20 --no-pager
```

### 設定與使用

| 設定 | 預設 | 用途 |
| --- | --- | --- |
| `TARGET_RATIO` | `0.30` | 整機記憶體用量的目標比例 |
| `HEADROOM_MIB` | `1024` | 可用記憶體不超過此值時不再佔用 |
| `STEP_MIB` | `128` | 每輪佔用或釋放的大小 |
| `INTERVAL_SECONDS` | `2` | 檢查間隔 |
| `HEARTBEAT_SECONDS` | `600` | 佔用量沒變時，多久寫一行日誌 |

用 `sudo systemctl edit adaptive-memory-reserve` 覆寫設定，再 `sudo systemctl restart adaptive-memory-reserve`。

每輪只釋放一塊，其他程式突然要大量記憶體時可能來不及退讓，請留足夠的 `HEADROOM_MIB`。它只處理記憶體，不會拉高 CPU 或網路使用率。

### 維護與驗證

更新時執行 `git pull --ff-only`，重做上面的 `install`，再 `sudo systemctl daemon-reload` 並重新啟動服務。日誌中的 `used_mib` 應接近 `target_mib`，相差在一兩塊以內。停止服務就會釋放記憶體，移除：

```sh
sudo systemctl disable --now adaptive-memory-reserve
sudo rm -rf /etc/systemd/system/adaptive-memory-reserve.service /etc/systemd/system/adaptive-memory-reserve.service.d /opt/adaptive-memory-reserve
sudo systemctl daemon-reload
```

© 2026 kk311intl，採用 [MIT](LICENSE) 授權。

## 日本語

Linux ホストのメモリ使用量を指定した割合に保ち、他のプログラムがメモリを必要とするときは自動で譲ります。

プログラミングに慣れていない場合は、リポジトリの URL と次のプロンプトを、ファイルを読みコマンドを実行できる AI に渡してください。

> まずこのリポジトリの README、adaptive_memory_reserve.py、adaptive-memory-reserve.service を読み、私の Linux ホストへの導入を案内してください。これは Python 製の systemd サービスで、空いているメモリを確保し、ホスト全体の使用量を指定した割合に保ちます。私はコードを書けないので、各コマンドと期待される結果を説明し、不足しているログイン方法と希望の割合だけを質問してください。先にホストの総メモリと既存サービスの使用量を確認し、それに合わせて MemoryHigh、MemoryMax、HEADROOM_MIB を調整して、他のサービスがメモリ不足にならないようにしてください。私の同意なしに他のサービスを再起動・変更しないでください。既存のプログラムをそのまま使い、書き直さないでください。最後にサービスの状態とログを確認し、調整・更新・削除の方法を説明してください。

Oracle Cloud Always Free のインスタンスは、7 日間の CPU（P95）、ネットワーク、メモリ（A1）の使用率がすべて 20% 未満だと、アイドルと判定され回収されることがあります。このプログラムはメモリ使用量を `TARGET_RATIO` まで引き上げ、アイドル状態の A1 がこの条件に当てはまらないようにします。判定方法は Oracle の公式説明に従ってください。

- 目標より少なければ毎回 1 ブロックを確保し、多ければ 1 ブロックを解放します。
- 空きメモリが `HEADROOM_MIB` 以下なら確保しません。
- メモリ不足のときは最初に終了され、5 秒後に再起動して少しずつ確保し直します。

### 導入

Linux、Python 3、systemd、root 権限が必要です。標準ライブラリだけを使います。サンプル unit の `MemoryHigh=6G` と `MemoryMax=7G` はこのサービス自身の上限です。先にホストのメモリに合わせて変更してください。

```sh
git clone https://github.com/kk311intl/adaptive-memory-reserve.git
cd adaptive-memory-reserve
sudo install -D -m 755 adaptive_memory_reserve.py /opt/adaptive-memory-reserve/adaptive_memory_reserve.py
sudo install -m 644 adaptive-memory-reserve.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now adaptive-memory-reserve
journalctl -u adaptive-memory-reserve -n 20 --no-pager
```

### 設定と利用

| 設定 | 初期値 | 用途 |
| --- | --- | --- |
| `TARGET_RATIO` | `0.30` | ホスト全体のメモリ使用量の目標割合 |
| `HEADROOM_MIB` | `1024` | 空きメモリがこの値以下なら確保しない |
| `STEP_MIB` | `128` | 1 回に確保・解放する大きさ |
| `INTERVAL_SECONDS` | `2` | 確認の間隔 |
| `HEARTBEAT_SECONDS` | `600` | 確保量が変わらないときにログを書く間隔 |

`sudo systemctl edit adaptive-memory-reserve` で設定を上書きし、`sudo systemctl restart adaptive-memory-reserve` で反映します。

1 回に解放するのは 1 ブロックだけです。他のプログラムが急に大量のメモリを求めると間に合わないことがあるため、`HEADROOM_MIB` に余裕を持たせてください。扱うのはメモリだけで、CPU やネットワークの使用率は上げません。

### 保守と検証

更新は `git pull --ff-only` のあと上の `install` をやり直し、`sudo systemctl daemon-reload` を実行してサービスを再起動します。ログの `used_mib` が `target_mib` に近く、差が 1～2 ブロック以内なら正常です。サービスを止めるとメモリは解放されます。削除：

```sh
sudo systemctl disable --now adaptive-memory-reserve
sudo rm -rf /etc/systemd/system/adaptive-memory-reserve.service /etc/systemd/system/adaptive-memory-reserve.service.d /opt/adaptive-memory-reserve
sudo systemctl daemon-reload
```

© 2026 kk311intl、[MIT](LICENSE) ライセンスで公開しています。

## English

Keeps a Linux host's memory use at a set ratio and gives memory back when other programs need it.

If you do not write code, give the repository link and this prompt to an AI that can read files and run commands:

> First read this repository's README, adaptive_memory_reserve.py and adaptive-memory-reserve.service, then walk me through installing it on my Linux host. It is a systemd service written in Python that holds idle memory so the host's overall use stays at a set ratio. I do not write code, so explain each command and its expected result, and ask only for missing host access and the ratio I want. First check the host's total memory and what existing services use, and adjust MemoryHigh, MemoryMax and HEADROOM_MIB so that other services never run short. Do not restart or change other services without my approval. Use the program as it is, without rewriting it. Finish by checking the service and its log, and explain how to adjust, update and remove it.

Oracle Cloud may reclaim an Always Free instance as idle when its CPU (P95), network and memory use (A1 shapes) all stay below 20% for 7 days. This program raises memory use to `TARGET_RATIO`, so an idle A1 no longer meets that condition. Oracle's own documentation is authoritative on how this is judged.

- Below the target it takes one block per round; above it, it releases one per round.
- It takes no more once available memory is at or below `HEADROOM_MIB`.
- When memory runs out it is the first to be killed, then restarts after 5 seconds and builds up again.

### Install

You need Linux, Python 3, systemd and root access. Only the standard library is used. `MemoryHigh=6G` and `MemoryMax=7G` in the sample unit limit this service itself; adjust them to your host first.

```sh
git clone https://github.com/kk311intl/adaptive-memory-reserve.git
cd adaptive-memory-reserve
sudo install -D -m 755 adaptive_memory_reserve.py /opt/adaptive-memory-reserve/adaptive_memory_reserve.py
sudo install -m 644 adaptive-memory-reserve.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now adaptive-memory-reserve
journalctl -u adaptive-memory-reserve -n 20 --no-pager
```

### Configure and use

| Setting | Default | Purpose |
| --- | --- | --- |
| `TARGET_RATIO` | `0.30` | Target ratio of the host's memory in use |
| `HEADROOM_MIB` | `1024` | Take no more once available memory is at or below this |
| `STEP_MIB` | `128` | Amount taken or released per round |
| `INTERVAL_SECONDS` | `2` | Seconds between checks |
| `HEARTBEAT_SECONDS` | `600` | Seconds between log lines while the reserve is unchanged |

Override settings with `sudo systemctl edit adaptive-memory-reserve`, then run `sudo systemctl restart adaptive-memory-reserve`.

Only one block is released per round, so a program that suddenly needs a lot may not get it in time; leave enough `HEADROOM_MIB`. It affects memory only and does not raise CPU or network use.

### Maintain and verify

To update, run `git pull --ff-only`, repeat the `install` steps above, then run `sudo systemctl daemon-reload` and restart the service. In the log, `used_mib` should stay within a block or two of `target_mib`. Stopping the service releases the memory. To remove it:

```sh
sudo systemctl disable --now adaptive-memory-reserve
sudo rm -rf /etc/systemd/system/adaptive-memory-reserve.service /etc/systemd/system/adaptive-memory-reserve.service.d /opt/adaptive-memory-reserve
sudo systemctl daemon-reload
```

© 2026 kk311intl, licensed under [MIT](LICENSE).
