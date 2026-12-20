# PocketTally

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

替身用内存模拟 QSettings，覆盖同一进程内模型重建、变更通知、归零和上限。不能证明 Q20 文件写入、QML 布局和重启恢复。
