# S3 · Open guest networking and probe command passthrough · 开放客体外网与探针命令透传

[English](#english) · [简体中文](#简体中文)

## English

2026-12-20 and 2026-12-21. Q20.DevKit v1.3.2 is the baseline. The opt-in `Q20_SIM_NET=open` mode, the `cmd NAME [--card]` probe passthrough and the mode-aware `tests/accept_sim.py network` check are unreleased changes on top of v1.3.2. All rows are `SIMULATOR-OBSERVED` unless stated otherwise. No physical Q20 was contacted.

### Environment

- S1 host: Ubuntu 24.04 x86_64, Docker, TCG without `/dev/kvm` or GPU, four vCPUs, 15 GB RAM. Guest configuration uses `Nehalem`, one vCPU and 2 GiB RAM.
- Image provenance, SDK versions and pinned runtime hashes are unchanged from [S1](simulator.md#english).

### A. Observed 2026-12-20 with the pre-1.3.0 tool revision

Recorded on the `simulator-integration` revision later merged into 1.3.0, plus the open-network and `cmd` changes:

| Level | Case | Observation |
|---|---|---|
| SIMULATOR-OBSERVED | Restricted snapshot started with `restrict=off` | Started `classic_ready` with `restrict=off`; ready in 16.3 s, but guest `en0` showed `ip_ok::error_no_ip_gateway` with empty gateway and nameservers (inherited from the restricted-boot DHCP reply) |
| FAILED | Link bounce and `devuser` route change | QMP `set_link net0` off for 6 s and 30 s then on did not renew DHCP (gateway and DNS remained empty). Guest `devuser` running `route add default` returned `Permission denied`; no elevation was attempted |
| SIMULATOR-OBSERVED | Open cold boot (`Q20_SIM_NET=open`) | Dedicated `Q20_SIM_HOME`: Classic selected at 42.7 s, `docker inspect` confirmed `restrict=off`, `Startup Completed` at 1249.8 s, deployment ready at about 2009 s (chunked `wait`), zero Slirp `Failed to send packet` lines throughout the boot, guest `en0` showed `ip_ok::yes` with gateway and DNS present; `save classic_net` succeeded |
| SIMULATOR-OBSERVED | `NetCheck` HTTPS HEAD (`example.org`) | Via `cmd demo.click`: round 1 (16.9 s) `network.roots: "119"`, `prepareMs: "13140"`, `totalMs: "14614"`, `http: "200"`, `qt: "0"`, label `HTTP 200 / Qt 0`; round 2 (0.3 s) `prepareMs: "0"`, `totalMs: "71"`, `http: "200"`, `qt: "0"`, same label |
| SIMULATOR-OBSERVED | `HubCheck` self-test (restricted snapshot) | Via `cmd`: publish 1 (8.4 s) and 2 (2.1 s) raised `hub.published` to `"1"` and `"2"` with all `uds.*` at `"0"`; `hub.open` / `hub.reject` / `hub.open` yielded `hub.matched` 1/0/1, `hub.caller: "other"`, `hub.pim: "1"`, `bb.action.VIEW` and labels `已打开本地测试条目` / `未匹配测试条目`; first card state took 9.1 s (4 connection resets); each `cmd hub.close --card` returned `hub.broker: "0"` and `hub.closed: "1"` in ~2.5–2.7 s; `hub.review` reported `last.caller: "other"` and `last.received: "3"` |
| SIMULATOR-OBSERVED | Real system-Hub tap (live open cold-boot VM) | Deployed `HubCheck` in 71.0 s (fast path) and published via `cmd demo.click`. A scratch QMP drag helper (not part of the kit) swiped up from the bottom bezel to minimise (Hub icon showed an unread badge) and right to open BlackBerry Hub, which listed `HubCheck / Local demo` (list icon blank, not investigated). `tap --frame 300 546` opened the card in ~16.1 s (7 connection resets): `hub.caller: "hub"`, `hub.matched: "1"`, `hub.pim: "1"`, `bb.action.VIEW`, `hub.pooled: "0"`, `hub.received: "1"`, label `已打开本地测试条目`. After `cmd hub.close --card`, a live screenshot showed the Hub again and `hub.review` reported `last.caller: "hub"`, `last.matched: "1"`, `last.done: "1"`, `last.pim: "1"`, `last.pooled: "1"`, `last.action: "bb.action.VIEW"`, `last.received: "1"` |
| FAILED | First-install fallback `rc=2` variant | `HubCheck` (16013 → 551422 bytes, after `Progress 0%...`) and `NetCheck` (15870 → 440738 bytes, after `Progress 100%...`) ended with `rc=2` and `Error: unable to find result reply` (`results=[]`). Immediate second `deploy` runs reported `Terminated` and `All files already in sync` (43–48 ms, `result::success`) and succeeded, which suggests (does not prove) the first transfer had completed on the guest |

### B. Re-verified 2026-12-21 with v1.3.2 plus this change

Fresh `NetCheck` (port 9101) and `HubCheck` (port 9103) projects generated with v1.3.2:

| Level | Case | Observation |
|---|---|---|
| SIMULATOR-OBSERVED | Restricted snapshot (`classic_ready`) | `start` reported `net: "restricted"`, `wait` ready in 14.3 s. `NetCheck` `run --probe` 80.5 s; `tests/accept_sim.py network` passed on the restricted branch (`network.roots: "119"`, `prepareMs: "14033"`, `totalMs: "14709"`, `http: "0"`, `qt: "3"`, label `HTTP 0 / Qt 3`) |
| SIMULATOR-OBSERVED | `HubCheck` `cmd` and `accept_sim.py hub` (restricted) | `run --probe` 41.6 s. `cmd Bad.Name` rejected locally (`rc=1`). `cmd demo.click` published `"1"` (5.7 s) and `"2"` (1.1 s) with all `uds.*` `"0"`. `cmd hub.open` reached card state in 7.2 s (3 connection resets, `hub.caller: "other"`, `hub.matched: "1"`); `cmd hub.close --card` returned `hub.broker: "0"`, `hub.closed: "1"` in 1.4 s. `tests/accept_sim.py hub` then passed on TCG (`rc=0`, `hub.published` 3 and 4, open/reject/open all matched). `status` reported `net: "restricted"` |
| SIMULATOR-OBSERVED | Open snapshot (`classic_net`) | `Q20_SIM_NET=open start --snapshot classic_net` reported `net: "open"` with the cold-boot note; `wait` ready in 13.0 s; `en0` showed `ip_ok::yes` with gateway and DNS present. `NetCheck` `deploy` 83.1 s. `tests/accept_sim.py network` passed on the open branch: round 1 `network.roots: "119"`, `prepareMs: "13738"`, `totalMs: "14929"`, `http: "200"`, `qt: "0"`, label `HTTP 200 / Qt 0`; round 2 `prepareMs: "1"`, `totalMs: "94"`, `http: "200"`, `qt: "0"`, same label. `status` reported `net: "open"`; stopped cleanly |

### Scope

UNVERIFIED: open networking under KVM or Podman, a re-run of the real system-Hub tap on the v1.3.2-based tool, a built-in swipe command, and any hardware equivalence (see [V4](device-v1.3.1.md#english) for device evidence).

## 简体中文

2026-12-20 与 2026-12-21。以 Q20.DevKit v1.3.2 为基线；可选 `Q20_SIM_NET=open` 模式、`cmd NAME [--card]` 探针命令透传以及按网络模式分流的 `tests/accept_sim.py network` 均为 v1.3.2 之上的未发布改动。除另有说明外均为 `SIMULATOR-OBSERVED`，未接触 Q20 真机。

### 环境

- S1 宿主机：Ubuntu 24.04 x86_64、Docker、纯 TCG（无 `/dev/kvm`、无 GPU）、4 vCPU、15 GB RAM；客体配置为 `Nehalem`、1 vCPU、2 GiB RAM。
- 镜像来源、SDK 版本与运行组件固定摘要同 [S1](simulator.md#简体中文)。

### A. 2026-12-20 基于 1.3.0 合入前工具版本的观测

记录于随后合入 1.3.0 的 `simulator-integration` 分支加上开放外网与 `cmd` 改动：

| 等级 | 项目 | 观测结果 |
|---|---|---|
| SIMULATOR-OBSERVED | 受限快照下以 `restrict=off` 启动 | 从 `classic_ready` 临时以 `restrict=off` 启动并在 16.3 s 就绪，但客体 `en0` 显示 `ip_ok::error_no_ip_gateway`，网关与 DNS 均为空（继承自受限启动的 DHCP 应答） |
| FAILED | 链路重连与 `devuser` 改路由 | QMP `set_link net0` 断开 6 s / 30 s 后重连未触发 DHCP 续租（网关与 DNS 仍为空）；以客体 `devuser` 执行 `route add default` 返回 `Permission denied`，未尝试提权 |
| SIMULATOR-OBSERVED | 开放外网冷启动（`Q20_SIM_NET=open`） | 独立 `Q20_SIM_HOME`：42.7 s 选中 Classic，`docker inspect` 确认 `restrict=off`，`Startup Completed` 为 1249.8 s，分段 `wait` 约 2009 s 就绪，全程 Slirp `Failed to send packet` 为 0 行，客体 `en0` 为 `ip_ok::yes` 且网关与 DNS 均非空，`save classic_net` 成功 |
| SIMULATOR-OBSERVED | `NetCheck` HTTPS HEAD（`example.org`） | 经 `cmd demo.click`：第 1 次（16.9 s）`network.roots: "119"`、`prepareMs: "13140"`、`totalMs: "14614"`、`http: "200"`、`qt: "0"`，界面 `HTTP 200 / Qt 0`；第 2 次（0.3 s）`prepareMs: "0"`、`totalMs: "71"`、`http: "200"`、`qt: "0"`，界面相同 |
| SIMULATOR-OBSERVED | `HubCheck` 自测（受限快照） | 经 `cmd`：两次发布使 `hub.published` 依次为 `"1"`（8.4 s）与 `"2"`（2.1 s），`uds.*` 全为 `"0"`；`hub.open` / `hub.reject` / `hub.open` 返回 `hub.matched` 1/0/1、`hub.caller: "other"`、`hub.pim: "1"`、`bb.action.VIEW`，界面为 `已打开本地测试条目` / `未匹配测试条目`；首次卡片状态耗时 9.1 s（4 次连接重置），每次 `cmd hub.close --card` 后约 2.5–2.7 s 返回 `hub.broker: "0"`、`hub.closed: "1"`；`hub.review` 返回 `last.caller: "other"`、`last.received: "3"` |
| SIMULATOR-OBSERVED | 真实系统 Hub 点击（冷启动实时画面） | 71.0 s（快路径）部署 `HubCheck` 并经 `cmd demo.click` 发布条目。使用临时 QMP 拖拽脚本（未合入仓库）从底边上滑最小化（Hub 图标出现未读红星）、右滑打开 BlackBerry Hub，列表中可见 `HubCheck / Local demo`（左侧图标空白，未排查）。`tap --frame 300 546` 后约 16.1 s（7 次连接重置）卡片就绪：`hub.caller: "hub"`、`hub.matched: "1"`、`hub.pim: "1"`、`bb.action.VIEW`、`hub.pooled: "0"`、`hub.received: "1"`，界面 `已打开本地测试条目`。`cmd hub.close --card` 后实时截图确认回到 Hub，`hub.review` 记录 `last.caller: "hub"`、`last.matched: "1"`、`last.done: "1"`、`last.pim: "1"`、`last.pooled: "1"`、`last.action: "bb.action.VIEW"`、`last.received: "1"` |
| FAILED | 首装回退 `rc=2` 变体 | `HubCheck`（16013 → 551422 字节，`Progress 0%...` 后）与 `NetCheck`（15870 → 440738 字节，`Progress 100%...` 后）首装均以 `rc=2` 退出并报 `Error: unable to find result reply`（`results=[]`）。随后立即重跑 `deploy` 均报告 `Terminated` 与 `All files already in sync`（43–48 ms，`result::success`）并成功，提示首次传输可能已在客体侧完成（属推断，未独立证实） |

### B. 2026-12-21 基于 v1.3.2 加上本改动的复测

使用 v1.3.2 新生成的 `NetCheck`（端口 9101）与 `HubCheck`（端口 9103）工程：

| 等级 | 项目 | 观测结果 |
|---|---|---|
| SIMULATOR-OBSERVED | 受限快照（`classic_ready`） | `start` 报告 `net: "restricted"`，`wait` 14.3 s 就绪。`NetCheck` `run --probe` 80.5 s；`tests/accept_sim.py network` 走受限分支通过（`network.roots: "119"`、`prepareMs: "14033"`、`totalMs: "14709"`、`http: "0"`、`qt: "3"`，界面 `HTTP 0 / Qt 3`） |
| SIMULATOR-OBSERVED | `HubCheck` `cmd` 与 `accept_sim.py hub`（受限） | `run --probe` 41.6 s。`cmd Bad.Name` 在本地被拒绝（`rc=1`）。`cmd demo.click` 两次发布依次为 `"1"`（5.7 s）与 `"2"`（1.1 s），`uds.*` 全为 `"0"`。`cmd hub.open` 在 7.2 s 读到卡片状态（3 次连接重置，`hub.caller: "other"`、`hub.matched: "1"`）；`cmd hub.close --card` 在 1.4 s 后返回 `hub.broker: "0"`、`hub.closed: "1"`。随后 `tests/accept_sim.py hub` 在 TCG 下直接通过（`rc=0`，`hub.published` 3 与 4，open/reject/open 全部匹配）。`status` 报告 `net: "restricted"` |
| SIMULATOR-OBSERVED | 开放快照（`classic_net`） | `Q20_SIM_NET=open start --snapshot classic_net` 报告 `net: "open"` 及冷启动提示，`wait` 13.0 s 就绪；`en0` 为 `ip_ok::yes` 且网关与 DNS 均非空。`NetCheck` `deploy` 83.1 s。`tests/accept_sim.py network` 走开放分支通过：第 1 次 `network.roots: "119"`、`prepareMs: "13738"`、`totalMs: "14929"`、`http: "200"`、`qt: "0"`，界面 `HTTP 200 / Qt 0`；第 2 次 `prepareMs: "1"`、`totalMs: "94"`、`http: "200"`、`qt: "0"`，界面相同。`status` 报告 `net: "open"`，已干净停机 |

### 适用范围

UNVERIFIED：KVM 或 Podman 下的开放外网模式、基于 v1.3.2 工具重跑真实系统 Hub 点击、内置滑动命令以及任何真机等价性（真机证据见 [V4](device-v1.3.1.md#简体中文)）。
