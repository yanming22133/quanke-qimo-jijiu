# Exam Command Center 桌面悬浮窗

多科复习计划的桌面端：浅色玻璃卡片，显示最近考试倒计时、今日三块、具体章节、勾选进度、本周时间表；支持手动编辑日期/时间/科目/章节。

## 环境

- Windows 10/11
- Node.js 18+（含 npm）
- Python 3.9+（只用标准库）
- 首次安装会下载 Electron（约 250 MB），之后离线可用

## 安装

在 skill 目录执行：

```powershell
python references/exam-widget/install_widget.py --project "F:\path\to\00_总控"
```

安装器会：

1. 把 `widget_ui.html` 复制到项目根目录；
2. 把 `electron/` 外壳复制到项目；
3. 如果缺少 Electron runtime，运行 `npm install`；
4. 写入当前用户开机自启（`HKCU\...\Run\ExamWidget`）并启动。

项目里必须已有 `make_multi_plan.py` 生成的 `plan.json`；没有也能装，只是显示空数据。

## 日常操作

| 操作 | 方法 |
|---|---|
| 拖动 | 按住顶部“考试总控” |
| 勾选完成 | 点任务右侧圆圈 |
| 折叠/展开 | 右上角“—” / “+” |
| 本周 | 底部“本周”；“返回今日”切回 |
| 编辑日程 | 底部“编辑”：日期选择器可选今天/未来；改时间、科目、第几章；可增删；保存 |
| 恢复自动 | 编辑面板 →“恢复自动”，删除该日期的手动覆盖 |
| 重载计划 | 改完 `plan.json` 后点“重载” |
| 打开总控 | 点“总控” |
| 退出 | 右上角“×” |

## 数据文件

| 文件 | 作用 |
|---|---|
| `plan.json` | 自动排期，由 `make_multi_plan.py` 生成；不要手改 |
| `custom_schedule.json` | 手动覆盖，按日期存 `{tasks:[{start,end,course,task}]}`；重跑计划不会清除 |
| `widget_state.json` | 勾选状态 + 窗口位置 + 折叠状态 |

## 手动覆盖示例

```json
{
  "2026-12-01": {
    "tasks": [
      {"start": "08:30", "end": "10:45", "course": "战略管理", "task": "第1章 + 第2章"},
      {"start": "14:00", "end": "16:15", "course": "战略管理", "task": "第3章 + 第5章 5.1–5.3"},
      {"start": "19:30", "end": "21:45", "course": "投资学", "task": "第1–2章"}
    ]
  }
}
```

## 文件结构

```
exam-widget/
├─ install_widget.py          # 一键安装
├─ widget_ui.html             # 界面（HTML/CSS/JS）
└─ electron/
   ├─ main.js                 # 主进程：读 plan.json / custom_schedule.json
   ├─ preload.js              # IPC 桥
   ├─ package.json
   ├─ 安装开机自启.ps1
   └─ 卸载开机自启.ps1
```

## 设计说明

- 浅色玻璃 + 紫色主色 + 琥珀色倒计时；大号衬线数字作视觉锚点。
- 时间轴用细线 + 圆点；完成后变绿并降低饱和度。
- 不使用 emoji 图标；按钮为文字按钮。
- 参考 `dev/frontend-design`、`dev/ui-ux-pro-max`、`dev/taste-skill` 三个设计 skill 的规范。

## 卸载

```powershell
powershell -ExecutionPolicy Bypass -File "<项目>\electron\卸载开机自启.ps1"
```

然后删除 `<项目>\electron` 与 `<项目>\widget_ui.html` 即可；`plan.json` 与复习资料不受影响。
