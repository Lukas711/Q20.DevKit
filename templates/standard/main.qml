import bb.cascades 1.0
Page {
    Container {
        horizontalAlignment: HorizontalAlignment.Fill
        Label { text: "@NAME@" }
        Label { text: "次数 " + backend.count }
        Button {
            text: "加一"
            onClicked: backend.increment()
        }
    }
}
