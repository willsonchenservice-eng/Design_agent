#!/bin/bash
# Design Taste Agent - 自动化守护进程管理

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
PLIST_NAME="com.wangzai.design-taste-agent.auto-evolve"
PLIST_FILE="$SCRIPT_DIR/$PLIST_NAME.plist"
LAUNCHD_DIR="$HOME/Library/LaunchAgents"
LOG_DIR="$PROJECT_ROOT/logs"

echo "🎨 Design Taste Agent - 自动化管理"
printf "=%.0s" {1..60}
echo ""

case "$1" in
    start)
        echo "▶  启动自动化守护进程..."

        # 创建日志目录
        mkdir -p "$LOG_DIR"

        # 复制 plist 文件
        cp "$PLIST_FILE" "$LAUNCHD_DIR/"

        # 加载服务
        launchctl load "$LAUNCHD_DIR/$PLIST_NAME.plist"

        echo "✅ 自动化已启动！"
        echo "   - 每 6 小时自动进化一次"
        echo "   - 日志: $LOG_DIR/"
        echo "   - 查看状态: ./scripts/daemon.sh status"
        ;;

    stop)
        echo "⏹  停止自动化守护进程..."

        # 卸载服务
        launchctl unload "$LAUNCHD_DIR/$PLIST_NAME.plist" 2>/dev/null || true

        # 删除 plist 文件
        rm -f "$LAUNCHD_DIR/$PLIST_NAME.plist"

        echo "✅ 自动化已停止"
        ;;

    status)
        echo "📊 自动化状态:"

        if launchctl list | grep -q "$PLIST_NAME"; then
            echo "   ✅ 运行中"
            echo "   📅 下次运行: ~6 小时后"
            echo "   📁 日志:"
            echo "      - stdout: $LOG_DIR/auto-evolve.stdout.log"
            echo "      - stderr: $LOG_DIR/auto-evolve.stderr.log"
        else
            echo "   ❌ 未运行"
            echo "   💡 启动: ./scripts/daemon.sh start"
        fi

        echo ""
        echo "📊 设计品味状态:"
        if [ -f "$PROJECT_ROOT/taste/profile.yaml" ]; then
            FEEDBACK_COUNT=$(grep "feedback_count" "$PROJECT_ROOT/taste/profile.yaml" | awk '{print $2}' || echo "0")
            echo "   - 累计反馈: $FEEDBACK_COUNT 条"

            if ls "$PROJECT_ROOT/generations/"*/ 2>/dev/null | head -1 | grep -q .; then
                LATEST_GEN=$(ls -dt "$PROJECT_ROOT/generations/"*/ | head -1 | xargs basename)
                echo "   - 最新生成: $LATEST_GEN"
            fi
        fi
        ;;

    logs)
        echo "📋 最新日志:"
        printf -- "-%.0s" {1..60}
        echo ""
        if [ -f "$LOG_DIR/auto-evolve.stdout.log" ]; then
            tail -50 "$LOG_DIR/auto-evolve.stdout.log"
        else
            echo "   (暂无日志)"
        fi
        ;;

    *)
        echo "使用方法:"
        echo "  ./scripts/daemon.sh start   - 启动自动化（每 6 小时进化一次）"
        echo "  ./scripts/daemon.sh stop    - 停止自动化"
        echo "  ./scripts/daemon.sh status  - 查看状态"
        echo "  ./scripts/daemon.sh logs    - 查看日志"
        ;;
esac
