# Triggers Client for Wolf

在 amd64 主機上將官方 Triggers.Client_4.10.2_amd64.deb 放入專案根目錄。Dockerfile 會比對 SHA-256，並用從該版本內嵌的公鑰驗證簽章。

```sh
docker build --platform linux/amd64 -t triggers-client-wolf:local .
PYTHONPATH=scripts python3 -m unittest discover tests
bash tests/persistence.sh
docker run --rm --network none -v "$PWD/tests:/tests:ro" --entrypoint bash triggers-client-wolf:local /tests/headless.sh
bash tests/gpu.sh
```

[部署](docs/deployment.md) · [執行架構](docs/architecture.md) · [更新與回退](docs/updater.md) · [故障排查](docs/troubleshooting.md) · [實機驗收](tests/performance.md)

Actions 會檢查上游 digest、測試、產生 SBOM 並掃描漏洞。確認重新散布權後才可手動發布 edge。固定版、stable 和 latest 另需操作員確認實機驗收。未授予第三方套件散布權。
