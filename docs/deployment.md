# Wolf 部署

先配置 Docker NVIDIA Container Toolkit，執行 bash tests/gpu.sh。將 wolf/app.toml 合併至目標 profile，核對主機 input、uinput 裝置編號及 IPC 政策。範本共用主機 IPC，請限於可信主機使用。Wolf 端另需設定 NVENC。使用遠端 registry 時將 image 改為已驗收的固定標籤。

保持 Triggers Client 標題，確認 Wolf 將該 profile 專用資料夾掛至 /home/retro，且 PUID、PGID 可以寫入。不要在不同使用者間共用 HOME。備份整個 HOME，保護 keyrings 與帳號資料。等遊戲存檔並退出、Session 結束後再換映像或重啟 Wolf。
