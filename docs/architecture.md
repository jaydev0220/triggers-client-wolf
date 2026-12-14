# 執行架構

Debian 階段驗證並抽出 ELF 與 GStreamer 外掛。Fedora GOW 管理 UID、裝置與 Sway。Sway 啟動 D-Bus，bootstrap 啟動 Secret Service。Launcher 管理 Java。映像不含遊戲、Java 或主機驅動。

Python supervisor 在整段 Session 持有 HOME 專用鎖，以 Linux subreaper 等待後代程序，收到 SIGTERM 時轉送至 Launcher 程序群組。獨立建立程序群組的遊戲需另驗停止流程。Wolf 管理音訊、輸入及編碼。
