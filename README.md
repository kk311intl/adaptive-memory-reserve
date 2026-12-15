# Adaptive Memory Reserve

把 Linux 主機的整機記憶體用量維持在指定比例的小程式，其他程式需要記憶體時會自動退讓。只用 Python 標準函式庫，以 systemd 服務常駐。

## 用途

Oracle Cloud Always Free 的運算執行個體，若 7 天內 CPU（P95）、網路、記憶體（A1 機型）使用率都低於 20%，可能被判定為閒置而回收。這支程式把記憶體用量撐到 `TARGET_RATIO`，讓閒置的 A1 不會因為記憶體用量過低而符合條件。判定方式以 Oracle 官方說明為準。

## 運作方式

每隔 `INTERVAL_SECONDS` 秒讀一次 `/proc/meminfo`，以 `MemTotal - MemAvailable` 作為整機用量：

- 用量低於目標，且可用記憶體多於 `HEADROOM_MIB`：佔用一塊（最多 `STEP_MIB`）匿名記憶體，並逐頁寫入，確保實際配置。
- 用量高於目標（例如其他程式用量增加）：每輪釋放一塊。
- 範例 unit 設 `OOMScoreAdjust=1000`，記憶體不足時最先被砍；`Restart=always` 會在 5 秒後重新啟動並逐步佔回。

日誌只在佔用量變動時寫，另每 `HEARTBEAT_SECONDS` 秒一行心跳。

## 環境變數

| 變數 | 預設 | 說明 |
| --- | --- | --- |
| `TARGET_RATIO` | `0.30` | 整機記憶體用量目標比例 |
| `HEADROOM_MIB` | `1024` | 可用記憶體不超過此值時不再佔用 |
| `STEP_MIB` | `128` | 每輪佔用或釋放的大小 |
| `INTERVAL_SECONDS` | `2` | 檢查間隔 |
| `HEARTBEAT_SECONDS` | `600` | 佔用量沒變時的心跳日誌間隔 |

## 安裝

```sh
git clone https://github.com/kk311intl/adaptive-memory-reserve.git
cd adaptive-memory-reserve
sudo install -D -m 755 adaptive_memory_reserve.py /opt/adaptive-memory-reserve/adaptive_memory_reserve.py
sudo install -m 644 adaptive-memory-reserve.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now adaptive-memory-reserve.service
journalctl -u adaptive-memory-reserve.service -f
```

範例 unit 的 `MemoryHigh=6G`、`MemoryMax=7G` 是本服務自己的上限，依主機記憶體大小與目標比例調整。修改設定用 `sudo systemctl edit adaptive-memory-reserve.service` 覆寫，再 `sudo systemctl restart adaptive-memory-reserve.service`。

## 移除

停止服務即釋放佔用的記憶體。

```sh
sudo systemctl disable --now adaptive-memory-reserve.service
sudo rm -f /etc/systemd/system/adaptive-memory-reserve.service
sudo rm -rf /etc/systemd/system/adaptive-memory-reserve.service.d /opt/adaptive-memory-reserve
sudo systemctl daemon-reload
```

## 注意事項

- 只處理記憶體用量，不會拉高 CPU 或網路使用率。
- 每輪只釋放一塊（預設每 2 秒 128 MiB），其他程式突然大量配置時可能來不及退讓，請保留足夠的 `HEADROOM_MIB` 與目標比例餘裕。
- 僅支援 Linux。
