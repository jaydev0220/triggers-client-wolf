# 更新與回退

預設 TRIGGERS_AUTO_UPDATE=1、TRIGGERS_UPDATE_CHANNEL=stable。TRIGGERS_UPDATE_TIMEOUT 與 TRIGGERS_DOWNLOAD_TIMEOUT 分別為 15、120 秒。TRIGGERS_KEEP_VERSIONS 預設 2。TRIGGERS_LOG_LEVEL=error 可隱藏啟動版本訊息。

在 ~/.local/share/triggers-runtime 內分區下載。只接受固定 GitHub 專案、版本與檔名，驗證 Ed25519、BLAKE2b、簽署註記、ELF 及動態依賴。僅取出兩個指定檔案。current 原子切換。15 秒內非零退出時重試舊版與映像種子。網路或驗證失敗沿用現有版本。

指定 TRIGGERS_VERSION=4.10.2 可回退，再移除設定即可追蹤 stable。TRIGGERS_AUTO_UPDATE=0 優先保留目前版本。若上游更換金鑰、封裝格式或新增必要資源，需重新審查並更新映像。
