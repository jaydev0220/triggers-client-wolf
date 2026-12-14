# 故障排查

- 沒有視窗時查看 docker logs、HOME 寫入權與 Sway socket。確認同一 profile 沒有另一個執行中的工作階段。
- 無法保留登入時確認 D-Bus、Secret Service 和金鑰圈解鎖提示。不要刪除 keyrings。
- 黑畫面時分別檢查容器 EGL、Minecraft F3 renderer 與 Wolf 編碼日誌。單靠 nvidia-smi 無法判定遊戲渲染器。
- 若 Launcher 提示內建更新，先退出再重新開啟 Wolf App，避免同時操作兩個更新流程。
