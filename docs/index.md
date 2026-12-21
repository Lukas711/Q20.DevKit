# Guide to the kit · 按任务查阅

[English](#english) · [简体中文](#简体中文)

## English

| Task | Read | Reuse |
|---|---|---|
| SDK, scaffolding, packaging and entry point | [Build](build.md#english) | q20, templates/common |
| First app | [Quick start](../QUICKSTART.md) | templates/standard |
| Build passes but behavior is wrong | [Troubleshooting](../knowledge/symptoms.md#english) | tests/check_scene.py |
| Chinese text, keyboard, trackpad, scrolling and performance | [UI](ui.md#english) | libraries/probe |
| HTTPS, connections, storage, background and media | [Runtime](runtime.md#english) | templates/network |
| Hub, notifications and cards | [Integration](hub.md#english) | templates/hub |
| Network and Hub checks on hardware | [Acceptance](acceptance.md#english) | tests/accept_demo.py |
| Installation, diagnostics and handoff | [Device](device.md#english) | q20 |
| Check logic and UI without hardware | [Simulator](simulator.md#english) | simulator/q20sim.py, tests/accept_sim.py |
| Evidence and limits | [Source map](../evidence/source-map.md#english) | [Validation](../evidence/validation-report.md#english) |
| New project and handoff | [Checklist](../checklists/workflow.md#english) | tests/build.sh |

D, P, B, T, A and C refer to the historical records in the source map. No access to those projects is needed. Unless marked v4, the observations cover only the tested Classic. [V4](../evidence/device-v1.3.1.md#english) records the completed four-template hardware acceptance, and [S1](../evidence/simulator.md#english) and [S2](../evidence/simulator-v1.3.0.md#english) record simulator results separately. Use v1.3.2 for the current evidence and Docker/Podman workflow.

## 简体中文

| 现在要解决的问题 | 读这里 | 复用位置 |
|---|---|---|
| 环境、脚手架、打包和入口 | [构建](build.md#简体中文) | q20、templates/common |
| 第一个应用 | [快速开始](../QUICKSTART.md) | templates/standard |
| 编译能过，运行不对 | [排错表](../knowledge/symptoms.md#简体中文) | tests/check_scene.py |
| 中文、键盘、触控板、滚动、性能 | [界面](ui.md#简体中文) | libraries/probe |
| HTTPS、长连接、存储、后台、音视频 | [数据与媒体](runtime.md#简体中文) | templates/network |
| Hub、通知与卡片 | [系统集成](hub.md#简体中文) | templates/hub |
| 网络及 Hub 真机复验 | [模板验收](acceptance.md#简体中文) | tests/accept_demo.py |
| 安装、诊断与交付 | [真机](device.md#简体中文) | q20 |
| 没有真机时先排查逻辑与界面树 | [模拟器预检](simulator.md#简体中文) | simulator/q20sim.py、tests/accept_sim.py |
| 事实来源、可信度与适用边界 | [证据地图](../evidence/source-map.md#简体中文) | [验证记录](../evidence/validation-report.md#简体中文) |
| 新项目和交付验收 | [清单](../checklists/workflow.md#简体中文) | tests/build.sh |

文中 D、P、B、T、A、C 加数字引用证据地图。未标明 v4 的历史实测只证明当时那台 Classic 的表现。新工程不需要访问这些历史仓库。[V4](../evidence/device-v1.3.1.md#简体中文) 记录四模板真机验收，[S1](../evidence/simulator.md#简体中文) 和 [S2](../evidence/simulator-v1.3.0.md#简体中文) 分别记录模拟器观测。使用 v1.3.2 获取当前证据与 Docker/Podman 流程。
