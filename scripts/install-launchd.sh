#!/bin/bash
# 安装/卸载 Eagle 库自动同步的 launchd 服务

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
PLIST_NAME="com.wangzai.design-taste-agent.sync-eagle"
PLIST_SOURCE="$SCRIPT_DIR/$PLIST_NAME.plist"
PLIST_DEST="$HOME/Library/LaunchAgents/$PLIST_NAME.plist"
LOG_DIR="$PROJECT_ROOT/logs"

echo "=== Design Taste Agent - Eagle 自动同步 ==="
echo ""

# 确保日志目录存在
mkdir -p "$LOG_DIR"

case "${1:-install}" in
    install)
        echo "正在安装 launchd 服务..."

        # 复制 plist 文件
        cp "$PLIST_SOURCE" "$PLIST_DEST"
        echo "✓ 已复制 plist 到: $PLIST_DEST"

        # 加载服务
        if launchctl list | grep -q "$PLIST_NAME"; then
            echo "服务已存在，先卸载..."
            launchctl unload "$PLIST_DEST" 2>/dev/null || true
        fi

        launchctl load "$PLIST_DEST"
        echo "✓ 已加载 launchd 服务"

        # 立即运行一次
        echo ""
        echo "立即运行一次同步..."
        cd "$PROJECT_ROOT" && python3 "$SCRIPT_DIR/sync-eagle-daemon.py"

        echo ""
        echo "✅ 安装完成！"
        echo ""
        echo "服务会在以下情况自动运行："
        echo "  - Eagle 库有变化时"
        echo "  - 每小时一次（保底）"
        echo "  - 电脑启动时"
        echo ""
        echo "查看日志: $LOG_DIR/"
        ;;

    uninstall)
        echo "正在卸载 launchd 服务..."

        if launchctl list | grep -q "$PLIST_NAME"; then
            launchctl unload "$PLIST_DEST" 2>/dev/null || true
            echo "✓ 已卸载 launchd 服务"
        else
            echo "服务未运行"
        fi

        if [ -f "$PLIST_DEST" ]; then
            rm "$PLIST_DEST"
            echo "✓ 已删除 plist 文件"
        fi

        echo ""
        echo "✅ 卸载完成！"
        ;;

    status)
        echo "服务状态:"
        if launchctl list | grep -q "$PLIST_NAME"; then
            echo "✓ 服务正在运行"
            launchctl list | grep "$PLIST_NAME"
        else
            echo "✗ 服务未运行"
        fi
        echo ""
        echo "最近的日志:"
        if ls -t "$LOG_DIR"/sync-eagle-*.log 2>/dev/null | head -1 | read -r latest_log; then
            echo "  $latest_log"
            echo ""
            tail -10 "$latest_log"
        else
            echo "  暂无日志"
        fi
        ;;

    run-once)
        echo "立即运行一次同步..."
        cd "$PROJECT_ROOT" && python3 "$SCRIPT_DIR/sync-eagle-daemon.py"
        ;;

    *)
        echo "用法: $0 [install|uninstall|status|run-once]"
        echo ""
        echo "  install   - 安装并启动服务"
        echo "  uninstall - 卸载服务"
        echo "  status    - 查看服务状态"
        echo "  run-once  - 立即运行一次同步"
        exit 1
        ;;
esac
