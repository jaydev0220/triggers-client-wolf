# NVIDIA 實機發布驗收

1. Moonlight 連線，登入 Microsoft，安裝支援的實例，確認 Java 下載及遊戲啟動。
2. 檢查 F3 NVIDIA renderer、Wolf NVENC 日誌與 Moonlight 統計。記錄 GPU、解析度、更新率、視距、模組與網路條件。
3. 探索新區域並長時間遊玩，觀測幀時間、掉幀、輸入、音畫同步、docker stats、VRAM 和磁碟使用。針對持續卡頓、軟體渲染或記憶體持續增長排查。
4. 關閉 Launcher，確認遊戲繼續運作。正常存檔退出後重建容器，驗證帳號、實例、設定、世界和 HWID。測試斷線重連及 SIGTERM，確認沒有殘留程序。
5. 使用新舊簽署版本測試更新、回退與離線重啟，檢查原生更新提示和 bootstrap 是否衝突。記錄結果再放行 stable。
