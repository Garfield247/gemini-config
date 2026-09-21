#!/usr/bin/env python3
"""
cockpit_manager.py: 赛博战斗舱声明式拓扑管理与自愈中枢 (标杆 3 核心)
提供零第三方依赖的强类型 Tmux 窗格探测、自愈编排与结构化状态输出。
"""

import json
import os
import subprocess
import sys


def run_tmux_cmd(args):
    """执行 tmux 命令并返回 stdout 结果"""
    try:
        res = subprocess.run(["tmux"] + args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        return res.stdout.strip()
    except subprocess.CalledProcessError as e:
        return None
    except FileNotFoundError:
        return None


def is_in_tmux():
    return bool(os.environ.get("TMUX"))


def get_current_session():
    return run_tmux_cmd(["display-message", "-p", "#{session_name}"])


def list_panes_structured():
    """获取当前窗口的所有窗格结构化数据"""
    fmt = "#{pane_id}|#{pane_index}|#{pane_width}|#{pane_height}|#{pane_active}|#{pane_current_command}|#{pane_current_path}|#{pane_pid}"
    raw = run_tmux_cmd(["list-panes", "-F", fmt])
    if not raw:
        return []

    panes = []
    for line in raw.splitlines():
        parts = line.split("|")
        if len(parts) >= 8:
            panes.append({
                "pane_id": parts[0],
                "index": int(parts[1]),
                "width": int(parts[2]),
                "height": int(parts[3]),
                "is_active": parts[4] == "1",
                "command": parts[5],
                "path": parts[6],
                "pid": int(parts[7]),
            })
    return panes


def cmd_status():
    """输出当前战斗舱拓扑全景 JSON"""
    if not is_in_tmux():
        print(json.dumps({"error": "Not in a tmux environment", "in_tmux": False}))
        return

    session = get_current_session()
    panes = list_panes_structured()
    obs_pane = run_tmux_cmd(["show-environment", "AGY_OBSERVER_PANE"])
    if obs_pane and "=" in obs_pane:
        obs_pane_id = obs_pane.split("=", 1)[1]
    else:
        obs_pane_id = None

    obs_alive = any(p["pane_id"] == obs_pane_id for p in panes)

    result = {
        "in_tmux": True,
        "session": session,
        "total_panes": len(panes),
        "observer_pane": obs_pane_id,
        "observer_alive": obs_alive,
        "panes": panes,
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))


def cmd_heal():
    """自愈三联屏布局：确保左上观测台与右侧 agy 窗格拓扑完备"""
    if not is_in_tmux():
        print("⚠️  当前不在 tmux 环境中，跳过自愈")
        return

    panes = list_panes_structured()
    obs_pane = run_tmux_cmd(["show-environment", "AGY_OBSERVER_PANE"])
    obs_id = obs_pane.split("=", 1)[1] if obs_pane and "=" in obs_pane else None

    # 检查观测台是否存活
    if not obs_id or not any(p["pane_id"] == obs_id for p in panes):
        # 观测台缺失，从当前窗格上方切出 35% 观测区并注册
        new_obs = run_tmux_cmd(["split-window", "-v", "-b", "-p", "35", "-P", "-F", "#{pane_id}"])
        if new_obs:
            run_tmux_cmd(["set-environment", "AGY_OBSERVER_PANE", new_obs])
            print(f"✅ [自愈中枢] 已成功重建左上观测台: {new_obs}")
    else:
        print(f"ℹ️  [自愈中枢] 战斗舱拓扑健康，观测台 ({obs_id}) 在线")


def main():
    if len(sys.argv) < 2:
        cmd_status()
        return

    action = sys.argv[1]
    if action == "status":
        cmd_status()
    elif action == "heal":
        cmd_heal()
    else:
        print(f"Unknown action: {action}. Available: status, heal")


if __name__ == "__main__":
    main()
