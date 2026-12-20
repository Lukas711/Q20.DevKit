import bb.cascades 1.0

Page {
    Container {
        horizontalAlignment: HorizontalAlignment.Fill
        topPadding: 64
        leftPadding: 56
        rightPadding: 56

        Label {
            horizontalAlignment: HorizontalAlignment.Center
            text: "当前次数"
        }
        Label {
            horizontalAlignment: HorizontalAlignment.Center
            textStyle.fontSize: FontSize.XXLarge
            text: "" + backend.count
        }
        Button {
            horizontalAlignment: HorizontalAlignment.Fill
            topMargin: 48
            text: backend.canIncrement ? "加一" : "已达上限"
            enabled: backend.canIncrement
            onClicked: backend.increment()
        }
        Button {
            horizontalAlignment: HorizontalAlignment.Fill
            topMargin: 24
            text: "归零"
            enabled: backend.count > 0
            onClicked: backend.reset()
        }
        Label {
            horizontalAlignment: HorizontalAlignment.Center
            visible: !backend.saved
            multiLine: true
            text: "保存失败，重启后次数可能丢失"
        }
    }
}
