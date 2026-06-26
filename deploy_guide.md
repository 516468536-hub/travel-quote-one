# 旅游报价 App - 部署与使用指南

## 📱 手机访问方案

### 方案一：同一 WiFi 下访问（最简单）

1. **启动服务**
   ```bash
   bash /Users/moushipeng/Desktop/旅游报价_app/start_web.sh
   ```

2. **查看 Mac 的局域网 IP**
   - 系统设置 → 网络 → 查看 IP 地址
   - 或终端运行：`ipconfig getifaddr en0`

3. **手机访问**
   - 确保手机连的是 **同一个 WiFi**
   - 手机浏览器打开：`http://你的电脑IP:5000`
   - 例如：`http://192.168.1.100:5000`

### 方案二：外网访问（手机用流量也能打开）

- 运行一键隧道脚本：
  ```bash
  bash /Users/moushipeng/Desktop/旅游报价_app/start_with_tunnel.sh
  ```
- 选择 `1) serveo.net` 或 `2) localhost.run`
- 脚本会自动生成一个公网地址，手机上直接打开即可

### 方案三：部署到云服务器（稳定长期运行）

推荐使用轻量云服务器（如阿里云、腾讯云，约 ¥30-50/月）：

1. **将程序上传到服务器**
2. **安装依赖**
   ```bash
   pip install flet
   ```
3. **运行服务**
   ```bash
   python3 旅游报价web版_手机版.py
   ```
4. **配置反向代理**（推荐用 nginx）
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       location / {
           proxy_pass http://127.0.0.1:5000;
           proxy_http_version 1.1;
           proxy_set_header Upgrade $http_upgrade;
           proxy_set_header Connection "upgrade";
       }
   }
   ```
5. **使用 PM2 保持运行**
   ```bash
   npm install -g pm2
   pm2 start 旅游报价web版_手机版.py --interpreter python3
   ```

## 🚀 一键部署到 Railway (免费)

1. 注册 https://railway.app
2. 创建新项目 → Deploy from GitHub
3. 上传程序到 GitHub 仓库
4. 添加 `requirements.txt`：
   ```
   flet>=0.85
   ```
5. 添加 `startup.sh`：
   ```bash
   python3 旅游报价web版_手机版.py
   ```
6. Railway 会自动分配公网域名

## 📋 程序文件说明

| 文件 | 说明 |
|------|------|
| `旅游报价web版_手机版.py` | 主程序（已优化为支持远程访问） |
| `start_web.sh` | 局域网启动脚本 |
| `start_with_tunnel.sh` | 公网隧道启动脚本 |
| `deploy_guide.md` | 本部署指南 |

## ⚠️ 注意事项

- 确保 Mac 防火墙允许 5000 端口入站连接
- 手机浏览器建议使用 Chrome 或 Safari 最新版
- 如果页面显示异常，尝试横屏或缩放
- 报价单会自动保存在 `~/旅游报价_quotes/` 目录中
