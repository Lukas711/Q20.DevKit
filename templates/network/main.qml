import bb.cascades 1.0
Page {
    Container {
        Label { text: backend.status }
        Button {
            objectName: "demoAction"
            text: "检查 example.org"
            onClicked: backend.check()
        }
    }
}
