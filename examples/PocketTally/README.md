# PocketTally

[English](#english) · [简体中文](#简体中文)

## English

An independent agent extended standard with reset, save feedback and a count limit. Only changes and host stubs are stored, avoiding a second copy of startup code. Start at the kit root.

```bash
./q20 new PocketTally --id org.example.pockettally --target ../PocketTally
cp examples/PocketTally/main.qml ../PocketTally/app/
cp examples/PocketTally/src/Model.hpp ../PocketTally/app/src/
cd ../PocketTally
./q20 build
./q20 test
```

For the offline model test return to the kit root with g++ installed.

```bash
mkdir -p .work
d=examples/PocketTally
g++ -std=c++98 -I"$d/offline" -I"$d/src" "$d/offline/check.cpp" -o .work/test-count
.work/test-count
```

In-memory QSettings covers model recreation in one process, change notifications, reset and limits. Q20 disk writes, layout and restart recovery remain unverified. For optional [VM checks](../../docs/simulator.md#english) run the project commands inside the generated PocketTally directory. S1 covered the original templates only.

## 简体中文

独立 Agent 基于 standard 加入归零、保存反馈与计数上限。为避免维护两份公共启动代码，只保留差异文件和主机测试替身。从工具包根目录重建。

```bash
./q20 new PocketTally --id org.example.pockettally --target ../PocketTally
cp examples/PocketTally/main.qml ../PocketTally/app/
cp examples/PocketTally/src/Model.hpp ../PocketTally/app/src/
cd ../PocketTally
./q20 build
./q20 test
```

离线模型测试在工具包根目录执行，需要 g++。

```bash
mkdir -p .work
d=examples/PocketTally
g++ -std=c++98 -I"$d/offline" -I"$d/src" "$d/offline/check.cpp" -o .work/test-count
.work/test-count
```

替身用内存模拟 QSettings，覆盖同一进程内模型重建、变更通知、归零和上限。不能证明 Q20 文件写入、QML 布局和重启恢复。 可在生成的 PocketTally 目录中按[虚拟机指南](../../docs/simulator.md#简体中文)预检。S1 只涵盖原始模板。
