import bb.cascades 1.0
Page {
    Container {
        Label { text: backend.status }
        Button {
            visible: !backend.card
            objectName: "demoAction"
            text: "创建 Hub 测试账户和条目"
            onClicked: backend.publish()
        }
        Button {
            visible: backend.card
            objectName: "closeAction"
            text: "返回 Hub"
            onClicked: backend.closeCard()
        }
    }
}
