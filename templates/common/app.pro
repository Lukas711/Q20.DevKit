APP_NAME = @NAME@
TARGET = @NAME@
CONFIG += qt warn_on debug_and_release cascades10
QMAKE_LFLAGS += -Wl,--no-undefined
INCLUDEPATH += src
SOURCES += src/main.cpp
include(feature.pri)

STAMP = $$(BB10_BUILD_STAMP)
DEFINES += BB10_BUILD_STAMP=\\\"$$STAMP\\\"
PORT = $$(Q20_PROBE)
!isEmpty(PORT):!equals(PORT, 0) {
    QT += network
    DEFINES += Q20_PROBE=$$PORT
    INCLUDEPATH += probe
    SOURCES += probe/bb10probe.cpp probe/cascades-dump.cpp
    HEADERS += probe/bb10probe.hpp probe/cascades-dump.hpp
}
